from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field

from app.constants import WATCHLIST_NAME_MAX_LENGTH
from app.models.asset import AssetType
from app.models.pagination import PageInfo
from app.models.quote import Quote
from app.models.search import ProviderError


class WatchlistCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=WATCHLIST_NAME_MAX_LENGTH)


class WatchlistUpdate(BaseModel):
    name: str = Field(..., min_length=1, max_length=WATCHLIST_NAME_MAX_LENGTH)


class Watchlist(BaseModel):
    id: int
    name: str
    created_at: str
    updated_at: str


class WatchlistItemCreate(BaseModel):
    asset_id: str = Field(
        ...,
        min_length=3,
        description="Asset id from search: '{type}:{provider_id}'",
        examples=["stock:BRK-B"],
    )


class WatchlistItem(BaseModel):
    id: int
    watchlist_id: int
    asset_id: str
    type: AssetType
    symbol: str
    name: str
    provider_id: str
    position: int
    created_at: str


class WatchlistSummary(Watchlist):
    items: list[WatchlistItem] = Field(description="Saved items without prices")


class WatchlistItemsOrder(BaseModel):
    asset_ids: list[str] = Field(
        ...,
        description="Every asset id on the watchlist, in the new order",
        examples=[["crypto:ethereum", "stock:BRK-B"]],
    )


class WatchlistDetailItem(WatchlistItem, Quote):
    error: Optional[ProviderError] = Field(
        default=None, description="Why prices are missing when the provider call failed"
    )


class WatchlistSort(str, Enum):
    saved = "saved"
    daily_change = "daily_change"


class WatchlistDetail(PageInfo, Watchlist):
    items: list[WatchlistDetailItem]
