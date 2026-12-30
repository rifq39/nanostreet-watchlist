from typing import List, Optional

from fastapi import HTTPException

from app.models.asset import Asset, AssetType
from app.models.watchlist import (
    Watchlist,
    WatchlistCreate,
    WatchlistItem,
    WatchlistItemCreate,
    WatchlistItemsOrder,
    WatchlistSummary,
    WatchlistUpdate,
)
from app.repositories.coingecko import CoinGeckoClient
from app.repositories.http import UpstreamError
from app.repositories.watchlists import WatchlistRepository
from app.repositories.yahoo import YahooClient
from app.utils import make_asset_id, parse_asset_id


class WatchlistService:
    def __init__(
        self,
        repository: WatchlistRepository,
        yahoo: YahooClient,
        coingecko: CoinGeckoClient,
    ):
        self.repository = repository
        self.yahoo = yahoo
        self.coingecko = coingecko

    def create(self, payload: WatchlistCreate) -> Watchlist:
        name = payload.name.strip()
        if not name:
            raise HTTPException(status_code=422, detail="Watchlist name is required")
        return self.repository.create(name)

    def list(self, limit: Optional[int] = None, before_id: Optional[int] = None) -> list[WatchlistSummary]:
        return [
            WatchlistSummary(**watchlist.model_dump(), items=self.repository.list_items(watchlist.id))
            for watchlist in self.repository.list(limit=limit, before_id=before_id)
        ]

    def update(self, watchlist_id: int, payload: WatchlistUpdate) -> Watchlist:
        name = payload.name.strip()
        if not name:
            raise HTTPException(status_code=422, detail="Watchlist name is required")
        updated = self.repository.update(watchlist_id, name)
        if updated is None:
            raise HTTPException(status_code=404, detail="Watchlist not found")
        return updated

    def delete(self, watchlist_id: int) -> None:
        deleted = self.repository.delete(watchlist_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Watchlist not found")

    def list_items(
        self, watchlist_id: int, limit: Optional[int] = None, offset: int = 0
    ) -> List[WatchlistItem]:
        if self.repository.get(watchlist_id) is None:
            raise HTTPException(status_code=404, detail="Watchlist not found")
        return self.repository.list_items(watchlist_id, limit=limit, offset=offset)

    def reorder_items(
        self, watchlist_id: int, payload: WatchlistItemsOrder
    ) -> List[WatchlistItem]:
        if self.repository.get(watchlist_id) is None:
            raise HTTPException(status_code=404, detail="Watchlist not found")

        asset_ids = [make_asset_id(*parse_asset_id(raw)) for raw in payload.asset_ids]
        if len(set(asset_ids)) != len(asset_ids):
            raise HTTPException(status_code=422, detail="Asset ids must not repeat")

        if not self.repository.reorder_items(watchlist_id, asset_ids):
            raise HTTPException(
                status_code=409,
                detail="Order must include every asset on this watchlist and nothing else",
            )
        return self.repository.list_items(watchlist_id)

    def remove_item(self, watchlist_id: int, asset_id: str) -> None:
        if self.repository.get(watchlist_id) is None:
            raise HTTPException(status_code=404, detail="Watchlist not found")
        asset_type, provider_id = parse_asset_id(asset_id)
        normalized_id = make_asset_id(asset_type, provider_id)
        deleted = self.repository.delete_item(watchlist_id, normalized_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Asset is not on this watchlist")

    def add_item(self, watchlist_id: int, payload: WatchlistItemCreate) -> WatchlistItem:
        if self.repository.get(watchlist_id) is None:
            raise HTTPException(status_code=404, detail="Watchlist not found")

        asset_type, provider_id = parse_asset_id(payload.asset_id)
        asset_id = make_asset_id(asset_type, provider_id)
        if self.repository.get_item(watchlist_id, asset_id) is not None:
            raise HTTPException(status_code=409, detail="Asset is already on this watchlist")

        asset = self._lookup_asset(asset_type, provider_id)
        try:
            return self.repository.add_item(watchlist_id, asset)
        except ValueError as exc:
            raise HTTPException(status_code=409, detail="Asset is already on this watchlist") from exc

    def _lookup_asset(self, asset_type: AssetType, provider_id: str) -> Asset:
        try:
            if asset_type == AssetType.stock:
                return self.yahoo.get_asset(provider_id)
            return self.coingecko.get_asset(provider_id)
        except UpstreamError as exc:
            status = 404 if exc.status_code == 404 else 502
            detail = "Unknown asset" if status == 404 else exc.message
            raise HTTPException(status_code=status, detail=detail) from exc
