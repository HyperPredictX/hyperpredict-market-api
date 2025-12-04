import asyncio
from app.aggregators.pyth.config import PRICE_FEED_IDS
from app.aggregators.pyth.connect_ws_by_pyth import (
    connect_ws_by_pyth,
)

if __name__ == "__main__":
    asyncio.run(connect_ws_by_pyth(PRICE_FEED_IDS))
