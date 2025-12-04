from __future__ import annotations
from typing import List, Literal
from pydantic import BaseModel, Field, validator

Resolution = Literal["3s", "15s", "1", "3", "5", "15", "30", "60", "120", "240", "D"]


class PriceBaseQuery(BaseModel):
    price_feed_id: str = Field(..., description="Pyth Price Feed ID (hex string)")


class PriceListQuery(PriceBaseQuery):
    resolution: Resolution
    from_ts: str = Field(..., description="UTC 'YYYY-mm-dd HH:MM:SS'")
    to_ts: str = Field(..., description="UTC 'YYYY-mm-dd HH:MM:SS'")

    @validator("from_ts", "to_ts")
    def _must_be_str(cls, v: str) -> str:
        if not isinstance(v, str):
            raise ValueError("must be string 'YYYY-mm-dd HH:MM:SS' (UTC)")
        return v


class Price(BaseModel):
    time: int
    value: float


class PriceListResponse(BaseModel):
    resolution: Resolution
    prices: List[Price]
