from app.repositories.coingecko import CoinGeckoClient
from app.repositories.yahoo import YahooClient
from app.services.quote_service import QuoteService
from app.services.search_service import SearchService


def get_yahoo_client() -> YahooClient:
    return YahooClient()


def get_coingecko_client() -> CoinGeckoClient:
    return CoinGeckoClient()


def get_search_service() -> SearchService:
    return SearchService(get_yahoo_client(), get_coingecko_client())


def get_quote_service() -> QuoteService:
    return QuoteService(get_yahoo_client(), get_coingecko_client())
