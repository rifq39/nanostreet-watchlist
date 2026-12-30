from typing import Any, Optional

from app.config import settings
from app.constants import (
    DEFAULT_INTERVAL,
    DEFAULT_NEWS_COUNT,
    DEFAULT_QUOTES_COUNT,
    DEFAULT_RANGE,
    STOCK_QUOTE_TYPES,
    YAHOO_SEARCH_RETRY_PARAMS,
)
from app.models.asset import Asset, AssetType
from app.repositories.http import UpstreamError, expect_dict, expect_list, get_json, unexpected_data
from app.utils import (
    as_text,
    make_asset_id,
    to_display_symbol,
    to_yahoo_symbol,
    yahoo_query_variants,
)


class YahooClient:
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = (base_url or settings.yahoo_base_url).rstrip("/")

    def search(
        self,
        query: str,
        quotes_count: int = DEFAULT_QUOTES_COUNT,
        news_count: int = DEFAULT_NEWS_COUNT,
    ) -> list[Asset]:
        assets: list[Asset] = []
        seen: set[str] = set()
        last_error: Optional[UpstreamError] = None
        any_success = False

        for variant in yahoo_query_variants(query):
            try:
                quotes = self._search_quotes(variant, quotes_count, news_count)
                any_success = True
            except UpstreamError as exc:
                last_error = exc
                continue

            for quote in quotes:
                if not isinstance(quote, dict):
                    continue
                asset = self._quote_to_asset(quote)
                if asset and asset.id not in seen:
                    seen.add(asset.id)
                    assets.append(asset)

        if not any_success and last_error:
            raise last_error
        return assets

    def _search_quotes(self, query: str, quotes_count: int, news_count: int) -> list[Any]:
        url = f"{self.base_url}/v1/finance/search"
        params: dict[str, Any] = {"q": query, "quotesCount": quotes_count, "newsCount": news_count}
        quotes = expect_list("yahoo", get_json("yahoo", url, params=params).get("quotes"))
        if quotes:
            return quotes
        # Yahoo sometimes answers a valid search with an empty list and caches it.
        # Ask once more with a changed URL so the retry can skip that cached answer.
        payload = get_json("yahoo", url, params={**params, **YAHOO_SEARCH_RETRY_PARAMS})
        return expect_list("yahoo", payload.get("quotes"))

    def get_asset(self, provider_id: str) -> Asset:
        chart = self.get_chart(provider_id)
        meta = expect_dict("yahoo", chart.get("meta"))
        symbol = to_yahoo_symbol(str(meta.get("symbol") or provider_id))
        name = meta.get("longName") or meta.get("shortName") or symbol
        return Asset(
            id=make_asset_id(AssetType.stock, symbol),
            type=AssetType.stock,
            symbol=to_display_symbol(symbol),
            name=str(name),
            provider_id=symbol,
            exchange=as_text(meta.get("fullExchangeName") or meta.get("exchangeName")),
        )

    def get_chart(
        self,
        provider_id: str,
        interval: str = DEFAULT_INTERVAL,
        range_: str = DEFAULT_RANGE,
    ) -> dict[str, Any]:
        symbol = to_yahoo_symbol(provider_id)
        payload = get_json(
            "yahoo",
            f"{self.base_url}/v8/finance/chart/{symbol}",
            params={"interval": interval, "range": range_},
        )
        if "chart" not in payload:
            raise unexpected_data("yahoo")
        chart = expect_dict("yahoo", payload.get("chart"))
        result = expect_list("yahoo", chart.get("result"))
        if not result:
            error = expect_dict("yahoo", chart.get("error"))
            if error and error.get("code") != "Not Found":
                reason = error.get("description") or error.get("code") or "unknown error"
                raise UpstreamError("yahoo", f"yahoo returned an error: {reason}")
            raise UpstreamError("yahoo", f"Unknown stock symbol {provider_id}", status_code=404)
        return expect_dict("yahoo", result[0])

    def get_charts(
        self,
        provider_ids: list[str],
        interval: str = DEFAULT_INTERVAL,
        range_: str = DEFAULT_RANGE,
    ) -> dict[str, dict[str, Any]]:
        """Charts for up to 20 symbols in one request. Yahoo leaves out unknown symbols."""
        payload = get_json(
            "yahoo",
            f"{self.base_url}/v7/finance/spark",
            params={"symbols": ",".join(provider_ids), "range": range_, "interval": interval},
        )
        charts = {}
        for row in expect_list("yahoo", expect_dict("yahoo", payload.get("spark")).get("result")):
            if not isinstance(row, dict) or not isinstance(row.get("symbol"), str):
                continue
            response = row.get("response")
            if isinstance(response, list) and response and isinstance(response[0], dict):
                charts[row["symbol"].upper()] = response[0]
        return charts

    def _quote_to_asset(self, quote: dict[str, Any]) -> Optional[Asset]:
        quote_type = str(quote.get("quoteType") or "").upper()
        symbol = quote.get("symbol")
        if quote_type not in STOCK_QUOTE_TYPES or not symbol:
            return None
        name = quote.get("longname") or quote.get("shortname") or symbol
        provider_id = to_yahoo_symbol(str(symbol))
        return Asset(
            id=make_asset_id(AssetType.stock, provider_id),
            type=AssetType.stock,
            symbol=to_display_symbol(provider_id),
            name=str(name),
            provider_id=provider_id,
            exchange=as_text(quote.get("exchDisp") or quote.get("exchange")),
        )
