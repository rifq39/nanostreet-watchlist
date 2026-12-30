from itertools import zip_longest
from typing import Optional

from app.constants import DEFAULT_NEWS_COUNT, DEFAULT_QUOTES_COUNT
from app.models.search import ProviderError, SearchResponse
from app.repositories.cache import TTLCache
from app.repositories.coingecko import CoinGeckoClient
from app.repositories.http import UpstreamError
from app.repositories.yahoo import YahooClient
from app.utils import paginate


class SearchService:
    def __init__(self, yahoo: YahooClient, coingecko: CoinGeckoClient, cache: Optional[TTLCache] = None):
        self.yahoo = yahoo
        self.coingecko = coingecko
        self.cache = cache or TTLCache(0)

    def search(
        self,
        query: str,
        quotes_count: int = DEFAULT_QUOTES_COUNT,
        news_count: int = DEFAULT_NEWS_COUNT,
        limit: Optional[int] = None,
        offset: int = 0,
    ) -> SearchResponse:
        # Later pages of the same search reuse the merged list.
        key = (query.strip().lower(), quotes_count, news_count)
        cached = self.cache.get(key)
        if cached is None:
            cached = self._search_all(query, quotes_count, news_count)
            if not cached[1]:
                self.cache.set(key, cached)
        results, errors = cached

        # Neither provider pages its search results, so slice the merged list here.
        page, next_offset = paginate(results, limit, offset)
        return SearchResponse(
            query=query,
            results=page,
            provider_errors=errors,
            total=len(results),
            next_offset=next_offset,
        )

    def _search_all(self, query: str, quotes_count: int, news_count: int):
        stocks = []
        coins = []
        errors: list[ProviderError] = []

        try:
            stocks = self.yahoo.search(query, quotes_count=quotes_count, news_count=news_count)
        except UpstreamError as exc:
            errors.append(ProviderError(provider=exc.provider, message=exc.message))

        try:
            coins = self.coingecko.search(query)
        except UpstreamError as exc:
            errors.append(ProviderError(provider=exc.provider, message=exc.message))

        # Alternate stocks and coins so the first page shows both.
        results = [asset for pair in zip_longest(stocks, coins) for asset in pair if asset is not None]

        # Yahoo ranks look-alikes first for queries like BRK.B, so lift exact matches.
        wanted = query.strip().upper()
        results.sort(
            key=lambda asset: wanted not in (asset.symbol.upper(), asset.provider_id.upper())
        )

        return results, errors
