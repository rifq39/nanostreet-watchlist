from typing import Any, Optional

from app.config import settings
from app.constants import COINGECKO_BATCH_SIZE, DEFAULT_DAYS, DEFAULT_VS_CURRENCY
from app.models.asset import Asset, AssetType
from app.repositories.http import UpstreamError, expect_list, get_json, unexpected_data
from app.utils import make_asset_id


class CoinGeckoClient:
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = (base_url or settings.coingecko_base_url).rstrip("/")

    def search(self, query: str) -> list[Asset]:
        payload = get_json(
            "coingecko",
            f"{self.base_url}/search",
            params={"query": query},
        )
        assets: list[Asset] = []
        for coin in expect_list("coingecko", payload.get("coins")):
            if not isinstance(coin, dict):
                continue
            asset = self._coin_to_asset(coin)
            if asset:
                assets.append(asset)
        return assets

    def get_asset(self, coin_id: str) -> Asset:
        try:
            payload = get_json(
                "coingecko",
                f"{self.base_url}/coins/{coin_id}",
                params={
                    "localization": "false",
                    "tickers": "false",
                    "market_data": "false",
                    "community_data": "false",
                    "developer_data": "false",
                },
            )
        except UpstreamError as exc:
            if exc.status_code == 404:
                raise UpstreamError("coingecko", f"Unknown crypto id {coin_id}", status_code=404) from exc
            raise
        asset = self._coin_to_asset(payload)
        if asset is None:
            raise UpstreamError("coingecko", f"Unknown crypto id {coin_id}", status_code=404)
        return asset

    def get_market_chart(
        self,
        coin_id: str,
        vs_currency: str = DEFAULT_VS_CURRENCY,
        days: int = DEFAULT_DAYS,
    ) -> dict[str, Any]:
        try:
            payload = get_json(
                "coingecko",
                f"{self.base_url}/coins/{coin_id}/market_chart",
                params={"vs_currency": vs_currency, "days": days},
            )
        except UpstreamError as exc:
            if exc.status_code == 404:
                raise UpstreamError("coingecko", f"Unknown crypto id {coin_id}", status_code=404) from exc
            raise
        # CoinGecko can answer 200 with an error body, which has no "prices" key.
        if "prices" not in payload:
            raise unexpected_data("coingecko")
        return payload

    def get_markets(self, coin_ids: list[str], vs_currency: str = DEFAULT_VS_CURRENCY) -> dict[str, dict[str, Any]]:
        """Current price and 24h change for many coins in one request."""
        payload = get_json(
            "coingecko",
            f"{self.base_url}/coins/markets",
            params={
                "vs_currency": vs_currency,
                "ids": ",".join(coin_ids),
                "per_page": COINGECKO_BATCH_SIZE,
                "precision": "full",
            },
            expect=list,
        )
        return {row["id"]: row for row in payload if isinstance(row, dict) and isinstance(row.get("id"), str)}

    def _coin_to_asset(self, coin: dict[str, Any]) -> Optional[Asset]:
        coin_id = coin.get("id")
        symbol = coin.get("symbol")
        name = coin.get("name")
        if not coin_id or not symbol or not name:
            return None
        rank = coin.get("market_cap_rank")
        exchange = f"rank {rank}" if rank else None
        return Asset(
            id=make_asset_id(AssetType.crypto, str(coin_id)),
            type=AssetType.crypto,
            symbol=str(symbol).upper(),
            name=str(name),
            provider_id=str(coin_id),
            exchange=exchange,
        )
