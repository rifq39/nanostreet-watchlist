from concurrent.futures import ThreadPoolExecutor
from functools import partial

from fastapi import HTTPException

from app.constants import DEFAULT_VS_CURRENCY, MAX_PARALLEL_QUOTES
from app.models.asset import AssetType
from app.models.search import ProviderError
from app.models.watchlist import WatchlistDetail, WatchlistDetailItem, WatchlistItem
from app.repositories.watchlists import WatchlistRepository
from app.services.quote_service import QuoteService, daily_change_info


class WatchlistDetailService:
    def __init__(self, repository: WatchlistRepository, quotes: QuoteService):
        self.repository = repository
        self.quotes = quotes

    def get_detail(self, watchlist_id: int, vs_currency: str = DEFAULT_VS_CURRENCY) -> WatchlistDetail:
        watchlist = self.repository.get(watchlist_id)
        if watchlist is None:
            raise HTTPException(status_code=404, detail="Watchlist not found")

        items = self.repository.list_items(watchlist_id)
        with ThreadPoolExecutor(max_workers=MAX_PARALLEL_QUOTES) as pool:
            # map() keeps the saved order.
            detailed = list(pool.map(partial(self._with_quote, vs_currency=vs_currency), items))
        return WatchlistDetail(**watchlist.model_dump(), items=detailed)

    def _with_quote(self, item: WatchlistItem, vs_currency: str) -> WatchlistDetailItem:
        try:
            quote = self.quotes.get_quote(item.asset_id, vs_currency=vs_currency)
        except HTTPException as exc:
            basis, definition = daily_change_info(item.type)
            provider = "yahoo" if item.type == AssetType.stock else "coingecko"
            return WatchlistDetailItem(
                **item.model_dump(),
                daily_change_basis=basis,
                daily_change_definition=definition,
                error=ProviderError(provider=provider, message=str(exc.detail)),
            )
        return WatchlistDetailItem(
            **item.model_dump(),
            **quote.model_dump(),
        )
