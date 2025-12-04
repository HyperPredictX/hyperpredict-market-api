from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from app.core.deps import get_ch_client
from app.v1.schemas.price import (
    PriceListQuery,
    PriceListResponse,
    Price,
    PriceBaseQuery,
)
from app.v1.repositories.price_repository import fetch_prices, fetch_latest_price
from clickhouse_connect.driver.client import Client
from starlette.concurrency import run_in_threadpool
import asyncio

router = APIRouter(prefix="/prices", tags=["price"])


@router.get("/latest", response_model=Price)
def get_latest_price(
    params: PriceBaseQuery = Depends(),
    ch: Client = Depends(get_ch_client),
):
    price = fetch_latest_price(ch, params.price_feed_id)
    if price is None:
        return Price(time=0, value=0.0)
    return price


@router.get("/", response_model=PriceListResponse)
def get_prices(params: PriceListQuery = Depends(), ch: Client = Depends(get_ch_client)):
    prices = fetch_prices(
        ch,
        params.price_feed_id,
        params.resolution,
        params.from_ts,
        params.to_ts,
    )
    return PriceListResponse(
        resolution=params.resolution,
        prices=prices,
    )


@router.websocket("/latest/ws")
async def ws_latest_price(
    websocket: WebSocket,
    price_feed_id: str,
    interval_sec: int = 1,
    ch: Client = Depends(get_ch_client),
):
    await websocket.accept()
    last_sent_time: int | None = None
    try:
        while True:
            price = await run_in_threadpool(fetch_latest_price, ch, price_feed_id)

            if price is None:
                if last_sent_time is None:
                    await websocket.send_json(
                        {
                            "time": 0,
                            "value": 0.0,
                        }
                    )
                    last_sent_time = 0
            else:
                if price.time != last_sent_time:
                    await websocket.send_json(
                        {
                            "time": price.time,
                            "value": price.value,
                        }
                    )
                    last_sent_time = price.time

            await asyncio.sleep(max(1, min(interval_sec, 60)))
    except WebSocketDisconnect:
        return
    except Exception:
        try:
            await websocket.close(code=1011)
        finally:
            return
