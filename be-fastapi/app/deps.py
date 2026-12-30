from app.config import settings
from app.repositories.cache import TTLCache
from app.repositories.coingecko import CoinGeckoClient
from app.repositories.watchlists import WatchlistRepository
from app.repositories.yahoo import YahooClient
from app.services.quote_service import QuoteService
from app.services.search_service import SearchService
from app.services.watchlist_detail_service import WatchlistDetailService
from app.services.watchlist_service import WatchlistService

# Services are built per request, so the caches live here.
quote_cache = TTLCache(settings.cache_ttl_seconds)
search_cache = TTLCache(settings.cache_ttl_seconds)


def get_yahoo_client() -> YahooClient:
    return YahooClient()


def get_coingecko_client() -> CoinGeckoClient:
    return CoinGeckoClient()


def get_search_service() -> SearchService:
    return SearchService(get_yahoo_client(), get_coingecko_client(), search_cache)


def get_quote_service() -> QuoteService:
    return QuoteService(get_yahoo_client(), get_coingecko_client(), quote_cache)


def get_watchlist_repository() -> WatchlistRepository:
    return WatchlistRepository()


def get_watchlist_service() -> WatchlistService:
    return WatchlistService(
        get_watchlist_repository(),
        get_yahoo_client(),
        get_coingecko_client(),
    )


def get_watchlist_detail_service() -> WatchlistDetailService:
    return WatchlistDetailService(get_watchlist_repository(), get_quote_service())
