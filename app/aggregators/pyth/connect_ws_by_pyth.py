import asyncio
import json
import datetime as dt
from typing import Iterable, List, Tuple

import aiohttp

from app.aggregators.pyth.client import client
from app.aggregators.pyth.config import (
    COLS,
    RECONNECT_BASE_SEC,
    RECONNECT_MAX_SEC,
)


def build_stream_url(
    price_feed_ids: Iterable[str],
) -> Tuple[str, List[Tuple[str, str]]]:
    base_url = "https://hermes.pyth.network/v2/updates/price/stream"

    params: List[Tuple[str, str]] = []
    for pid in price_feed_ids:
        params.append(("ids[]", pid))
    params.append(("encoding", "hex"))
    params.append(("parsed", "true"))

    return base_url, params


async def connect_ws_by_pyth(price_feed_ids: Iterable[str]):
    """
    /v2/updates/price/stream (SSE) から price を取得して ClickHouse に保存する。
    """
    backoff = RECONNECT_BASE_SEC

    url, params = build_stream_url(price_feed_ids)

    while True:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, timeout=None) as resp:
                    if resp.status != 200:
                        print(f"[pyth] HTTP {resp.status}, reconnecting in {backoff}s")
                        await asyncio.sleep(backoff)
                        backoff = min(RECONNECT_MAX_SEC, backoff * 2)
                        continue

                    print("[pyth] connected to Hermes price stream")

                    buffer_rows = []

                    async for raw_line in resp.content:
                        line = raw_line.decode().strip()
                        if not line:
                            continue

                        if not line.startswith("data:"):
                            continue

                        data_str = line[len("data:") :].strip()
                        if not data_str:
                            continue

                        try:
                            payload = json.loads(data_str)
                        except json.JSONDecodeError:
                            print(f"[pyth] failed to decode JSON: {data_str[:100]}...")
                            continue

                        parsed_list = payload.get("parsed") or []
                        now = dt.datetime.utcnow()

                        for item in parsed_list:
                            price_feed_id = item.get("id")
                            price_info = item.get("price") or {}

                            raw_price = price_info.get("price")
                            expo = price_info.get("expo")

                            if (
                                price_feed_id is None
                                or raw_price is None
                                or expo is None
                            ):
                                continue

                            value = float(raw_price) * (10.0 ** float(expo))

                            buffer_rows.append((price_feed_id, now, value))

                        if len(buffer_rows) >= 50:
                            client.insert(
                                "default.prices", buffer_rows, column_names=COLS
                            )
                            buffer_rows.clear()

            backoff = RECONNECT_BASE_SEC

        except Exception as e:
            print(f"[pyth] stream error: {e!r}, reconnecting in {backoff}s")
            await asyncio.sleep(backoff)
            backoff = min(RECONNECT_MAX_SEC, backoff * 2)
