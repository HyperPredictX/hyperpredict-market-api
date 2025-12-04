import datetime as dt
from typing import List, Optional
from fastapi import HTTPException
from app.lib.clickhouse.interval import interval_spec
from app.lib.clickhouse.runner import run_query
from app.v1.queries.price.price_sql import fetch_prices_sql, fetch_latest_price_sql
from app.v1.schemas.price import Price


def parse_ts_utc(ts_str: str) -> int:
    try:
        return int(
            dt.datetime.strptime(ts_str.strip(), "%Y-%m-%d %H:%M:%S")
            .replace(tzinfo=dt.timezone.utc)
            .timestamp()
        )
    except Exception:
        raise HTTPException(
            status_code=400, detail="from_ts/to_ts must be 'YYYY-mm-dd HH:MM:SS' in UTC"
        )


def fetch_latest_price(
    ch,
    price_feed_id: str,
) -> Optional[Price]:
    sql = fetch_latest_price_sql()
    row = ch.query(sql, parameters={"price_feed_id": price_feed_id}).first_row
    if not row:
        return None
    v, t = row[0], row[1]
    if v is None or t is None:
        return None
    return Price(time=int(t), value=float(v))


def fetch_prices(
    ch,
    price_feed_id: str,
    resolution: str,
    from_ts: str,
    to_ts: str,
) -> List[Price]:
    f = parse_ts_utc(from_ts)
    t = parse_ts_utc(to_ts)
    if t <= f:
        raise HTTPException(
            status_code=400, detail="to_ts must be greater than from_ts"
        )

    is_daily = resolution == "D"
    if is_daily:
        sql = fetch_prices_sql(is_daily=True)
    else:
        unit, value = interval_spec(resolution)
        sql = fetch_prices_sql(is_daily=False, unit=unit, value=value)

    rows = (
        run_query(ch, sql, {"price_feed_id": price_feed_id, "from": f, "to": t}) or []
    )
    return [
        Price(time=int(ti), value=float(v))
        for (ti, v) in rows
        if ti is not None and v is not None
    ]
