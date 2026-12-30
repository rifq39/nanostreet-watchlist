from pydantic import BaseModel, Field

from app.models.asset import AssetType


class WatchlistCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)


class WatchlistUpdate(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)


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


class WatchlistItemsOrder(BaseModel):
    asset_ids: list[str] = Field(
        ...,
        description="Every asset id on the watchlist, in the new order",
        examples=[["crypto:ethereum", "stock:BRK-B"]],
    )
