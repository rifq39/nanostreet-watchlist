from app.constants import DEFAULT_NEWS_COUNT, DEFAULT_QUOTES_COUNT
from app.models.search import ProviderError, SearchResponse
from app.repositories.coingecko import CoinGeckoClient
from app.repositories.http import UpstreamError
from app.repositories.yahoo import YahooClient


class SearchService:
    def __init__(self, yahoo: YahooClient, coingecko: CoinGeckoClient):
        self.yahoo = yahoo
        self.coingecko = coingecko

    def search(
        self,
        query: str,
        quotes_count: int = DEFAULT_QUOTES_COUNT,
        news_count: int = DEFAULT_NEWS_COUNT,
    ) -> SearchResponse:
        results = []
        errors: list[ProviderError] = []

        try:
            results.extend(
                self.yahoo.search(query, quotes_count=quotes_count, news_count=news_count)
            )
        except UpstreamError as exc:
            errors.append(ProviderError(provider=exc.provider, message=exc.message))

        try:
            results.extend(self.coingecko.search(query))
        except UpstreamError as exc:
            errors.append(ProviderError(provider=exc.provider, message=exc.message))

        # Yahoo ranks look-alikes first for queries like BRK.B, so lift exact matches.
        wanted = query.strip().upper()
        results.sort(
            key=lambda asset: wanted not in (asset.symbol.upper(), asset.provider_id.upper())
        )

        return SearchResponse(query=query, results=results, provider_errors=errors)
