from clickhouse_connect import get_client
from app.core.config import settings

client = get_client(
    host=settings.CLICKHOUSE_HOST,
    port=settings.CLICKHOUSE_PORT,
    username=settings.CLICKHOUSE_USER,
    password=settings.CLICKHOUSE_PASSWORD,
    database=settings.CLICKHOUSE_DATABASE,
    interface=settings.CLICKHOUSE_INTERFACE,
)

client.command(
    """
CREATE TABLE IF NOT EXISTS default.prices
(
  price_feed_id LowCardinality(String),
  ts       DateTime('UTC'),
  value   Float64  -- valuePx
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(ts)
ORDER BY (price_feed_id, ts)
"""
)

client.command(
    """
CREATE TABLE IF NOT EXISTS default.latest_prices
(
  price_feed_id LowCardinality(String),
  value_s AggregateFunction(argMax, Float64, DateTime),
  updated_at DateTime('UTC') DEFAULT now()
)
ENGINE = AggregatingMergeTree
ORDER BY (price_feed_id)
"""
)

client.command(
    """
CREATE MATERIALIZED VIEW IF NOT EXISTS default.mv_latest_prices
TO default.latest_prices AS
SELECT
  price_feed_id,
  argMaxState(value, ts) AS value_s
FROM default.prices
GROUP BY price_feed_id
"""
)
