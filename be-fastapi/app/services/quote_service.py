from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from fastapi import HTTPException

from app.models.asset import AssetType, make_asset_id
from app.models.quote import QuoteResponse
from app.repositories.coingecko import CoinGeckoClient
from app.repositories.http import UpstreamError
from app.repositories.yahoo import YahooClient

DAY_MS = 24 * 60 * 60 * 1000


def parse_asset_id(asset_id: str) -> tuple[AssetType, str]:
    if ":" not in asset_id:
        raise HTTPException(status_code=400, detail="Asset id must be '{type}:{provider_id}'")
    kind, provider_id = asset_id.split(":", 1)
    if kind not in {AssetType.stock.value, AssetType.crypto.value} or not provider_id:
        raise HTTPException(status_code=400, detail="Asset id must be '{type}:{provider_id}'")
    return AssetType(kind), provider_id


def _iso_from_unix(timestamp: Optional[float], millis: bool = False) -> Optional[str]:
    if timestamp is None:
        return None
    seconds = timestamp / 1000 if millis else timestamp
    return datetime.fromtimestamp(seconds, tz=timezone.utc).isoformat()


def _daily_change_percent(latest: Optional[float], previous: Optional[float]) -> Optional[float]:
    if latest is None or previous is None or previous == 0:
        return None
    return (latest - previous) / previous * 100


def _as_float(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


class QuoteService:
    def __init__(self, yahoo: YahooClient, coingecko: CoinGeckoClient):
        self.yahoo = yahoo
        self.coingecko = coingecko

    def get_quote(
        self,
        asset_id: str,
        vs_currency: str = "usd",
        days: int = 2,
        interval: str = "1d",
        range_: str = "5d",
    ) -> QuoteResponse:
        asset_type, provider_id = parse_asset_id(asset_id)
        try:
            if asset_type == AssetType.stock:
                return self._stock_quote(provider_id, interval=interval, range_=range_)
            return self._crypto_quote(provider_id, vs_currency=vs_currency, days=days)
        except UpstreamError as exc:
            status = 404 if exc.status_code == 404 else 502
            raise HTTPException(status_code=status, detail=exc.message) from exc

    def _stock_quote(self, provider_id: str, interval: str, range_: str) -> QuoteResponse:
        chart = self.yahoo.get_chart(provider_id, interval=interval, range_=range_)
        meta = chart.get("meta") or {}
        latest = _as_float(meta.get("regularMarketPrice"))
        latest_ts = meta.get("regularMarketTime")
        offset = meta.get("gmtoffset")
        tz = timezone(timedelta(seconds=offset)) if isinstance(offset, (int, float)) else timezone.utc

        timestamps = chart.get("timestamp") or []
        closes = (((chart.get("indicators") or {}).get("quote") or [{}])[0].get("close")) or []
        latest_date = (
            datetime.fromtimestamp(latest_ts, tz=tz).date() if latest_ts is not None else None
        )

        previous = None
        previous_ts = None
        last_close = None
        last_close_ts = None
        for ts, close in zip(timestamps, closes):
            close_value = _as_float(close)
            if close_value is None or ts is None:
                continue
            last_close = close_value
            last_close_ts = ts
            bar_date = datetime.fromtimestamp(ts, tz=tz).date()
            if latest_date is None or bar_date < latest_date:
                previous = close_value
                previous_ts = ts

        if latest is None:
            latest = last_close
            latest_ts = last_close_ts

        return QuoteResponse(
            id=make_asset_id(AssetType.stock, provider_id),
            type=AssetType.stock,
            provider_id=provider_id,
            latest_price=latest,
            previous_price=previous,
            daily_change_percent=_daily_change_percent(latest, previous),
            latest_dated=_iso_from_unix(latest_ts),
            previous_dated=_iso_from_unix(previous_ts),
            currency=meta.get("currency"),
        )

    def _crypto_quote(self, coin_id: str, vs_currency: str, days: int) -> QuoteResponse:
        payload = self.coingecko.get_market_chart(coin_id, vs_currency=vs_currency, days=days)
        points: list[tuple[float, float]] = []
        for item in payload.get("prices") or []:
            if not isinstance(item, (list, tuple)) or len(item) < 2:
                continue
            timestamp = _as_float(item[0])
            price = _as_float(item[1])
            if timestamp is None or price is None:
                continue
            points.append((timestamp, price))

        latest = points[-1][1] if points else None
        latest_ts = points[-1][0] if points else None
        previous = None
        previous_ts = None
        if latest_ts is not None and len(points) > 1:
            target = latest_ts - DAY_MS
            previous_ts, previous = min(points[:-1], key=lambda point: abs(point[0] - target))

        return QuoteResponse(
            id=make_asset_id(AssetType.crypto, coin_id),
            type=AssetType.crypto,
            provider_id=coin_id,
            latest_price=latest,
            previous_price=previous,
            daily_change_percent=_daily_change_percent(latest, previous),
            latest_dated=_iso_from_unix(latest_ts, millis=True),
            previous_dated=_iso_from_unix(previous_ts, millis=True),
            currency=vs_currency.upper(),
        )
