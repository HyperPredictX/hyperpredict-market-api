def fetch_latest_price_sql() -> str:
    return """
    SELECT
      argMaxMerge(value_s) AS value,
      toUnixTimestamp(max(updated_at)) AS updated_at
    FROM default.latest_prices
    WHERE price_feed_id = {price_feed_id:String}
    """


def fetch_prices_sql(
    is_daily: bool, unit: str | None = None, value: int | None = None
) -> str:
    if is_daily:
        return """
        SELECT
          toUnixTimestamp(toStartOfDay(ts)) AS t,
          argMax(value, ts) AS v
        FROM default.prices
        WHERE
          price_feed_id = {price_feed_id:String}
          AND ts >= toDateTime({from:Int64}, 'UTC')
          AND ts <  toDateTime({to:Int64},   'UTC')
        GROUP BY t ORDER BY t
        """
    return f"""
    SELECT
      toUnixTimestamp(toStartOfInterval(ts, INTERVAL {value} {unit})) AS t,
      argMax(value, ts) AS v
    FROM default.prices
    WHERE
       price_feed_id = {{price_feed_id:String}}
      AND ts >= toDateTime({{from:Int64}}, 'UTC')
      AND ts <  toDateTime({{to:Int64}},   'UTC')
    GROUP BY t ORDER BY t
    """
