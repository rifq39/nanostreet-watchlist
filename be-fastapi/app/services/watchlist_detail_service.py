from concurrent.futures import ThreadPoolExecutor
from functools import partial
from typing import Optional

from fastapi import HTTPException

from app.constants import DEFAULT_VS_CURRENCY, MAX_PARALLEL_QUOTES
from app.models.search import ProviderError
from app.models.watchlist import WatchlistDetail, WatchlistDetailItem, WatchlistItem, WatchlistSort
from app.repositories.http import UpstreamError
from app.repositories.watchlists import WatchlistRepository
from app.services.quote_service import QuoteService, daily_change_info
from app.utils import paginate


class WatchlistDetailService:
    def __init__(self, repository: WatchlistRepository, quotes: QuoteService):
        self.repository = repository
        self.quotes = quotes

    def get_detail(
        self,
        watchlist_id: int,
        vs_currency: str = DEFAULT_VS_CURRENCY,
        limit: Optional[int] = None,
        offset: int = 0,
        sort: WatchlistSort = WatchlistSort.saved,
    ) -> WatchlistDetail:
        watchlist = self.repository.get(watchlist_id)
        if watchlist is None:
            raise HTTPException(status_code=404, detail="Watchlist not found")

        items = self.repository.list_items(watchlist_id)
        if sort == WatchlistSort.daily_change:
            # Ranking needs every price before the page can be cut.
            detailed = self._with_quotes(items, vs_currency)
            # Highest first, missing values last. The sort is stable, so ties keep the saved order.
            detailed.sort(key=lambda i: (i.daily_change_percent is None, -(i.daily_change_percent or 0)))
            page, next_offset = paginate(detailed, limit, offset)
        else:
            # Only fetch prices for the items on this page.
            rows, next_offset = paginate(items, limit, offset)
            page = self._with_quotes(rows, vs_currency)

        return WatchlistDetail(
            **watchlist.model_dump(), items=page, total=len(items), next_offset=next_offset
        )

    def _with_quotes(self, items: list[WatchlistItem], vs_currency: str) -> list[WatchlistDetailItem]:
        with ThreadPoolExecutor(max_workers=MAX_PARALLEL_QUOTES) as pool:
            # map() keeps the saved order.
            return list(pool.map(partial(self._with_quote, vs_currency=vs_currency), items))

    def _with_quote(self, item: WatchlistItem, vs_currency: str) -> WatchlistDetailItem:
        try:
            quote = self.quotes.get_quote(item.asset_id, vs_currency=vs_currency)
        except UpstreamError as exc:
            basis, definition = daily_change_info(item.type)
            return WatchlistDetailItem(
                **item.model_dump(),
                daily_change_basis=basis,
                daily_change_definition=definition,
                error=ProviderError(provider=exc.provider, message=exc.message),
            )
        return WatchlistDetailItem(
            **item.model_dump(),
            **quote.model_dump(),
        )
