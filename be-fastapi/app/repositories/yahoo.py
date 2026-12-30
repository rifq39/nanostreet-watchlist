from typing import Any, Optional

from app.config import settings
from app.constants import (
    DEFAULT_INTERVAL,
    DEFAULT_NEWS_COUNT,
    DEFAULT_QUOTES_COUNT,
    DEFAULT_RANGE,
    STOCK_QUOTE_TYPES,
)
from app.models.asset import Asset, AssetType
from app.repositories.http import UpstreamError, get_json
from app.utils import make_asset_id, to_display_symbol, to_yahoo_symbol, yahoo_query_variants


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
                payload = get_json(
                    "yahoo",
                    f"{self.base_url}/v1/finance/search",
                    params={
                        "q": variant,
                        "quotesCount": quotes_count,
                        "newsCount": news_count,
                    },
                )
                any_success = True
            except UpstreamError as exc:
                last_error = exc
                continue

            for quote in payload.get("quotes") or []:
                asset = self._quote_to_asset(quote)
                if asset and asset.id not in seen:
                    seen.add(asset.id)
                    assets.append(asset)

        if not any_success and last_error:
            raise last_error
        return assets

    def get_asset(self, provider_id: str) -> Asset:
        chart = self.get_chart(provider_id)
        meta = chart.get("meta") or {}
        symbol = to_yahoo_symbol(str(meta.get("symbol") or provider_id))
        name = meta.get("longName") or meta.get("shortName") or symbol
        return Asset(
            id=make_asset_id(AssetType.stock, symbol),
            type=AssetType.stock,
            symbol=to_display_symbol(symbol),
            name=str(name),
            provider_id=symbol,
            exchange=meta.get("fullExchangeName") or meta.get("exchangeName"),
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
        result = ((payload or {}).get("chart") or {}).get("result")
        if not result:
            raise UpstreamError("yahoo", f"Unknown stock symbol {provider_id}", status_code=404)
        return result[0]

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
            exchange=quote.get("exchDisp") or quote.get("exchange"),
        )
