from itertools import zip_longest
from typing import Optional

from app.constants import DEFAULT_NEWS_COUNT, DEFAULT_QUOTES_COUNT
from app.models.search import ProviderError, SearchResponse
from app.repositories.coingecko import CoinGeckoClient
from app.repositories.http import UpstreamError
from app.repositories.yahoo import YahooClient
from app.utils import paginate


class SearchService:
    def __init__(self, yahoo: YahooClient, coingecko: CoinGeckoClient):
        self.yahoo = yahoo
        self.coingecko = coingecko

    def search(
        self,
        query: str,
        quotes_count: int = DEFAULT_QUOTES_COUNT,
        news_count: int = DEFAULT_NEWS_COUNT,
        limit: Optional[int] = None,
        offset: int = 0,
    ) -> SearchResponse:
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

        # Neither provider pages its search results, so slice the merged list here.
        page, next_offset = paginate(results, limit, offset)
        return SearchResponse(
            query=query,
            results=page,
            provider_errors=errors,
            total=len(results),
            next_offset=next_offset,
        )
