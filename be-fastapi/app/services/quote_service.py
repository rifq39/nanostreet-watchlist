from datetime import datetime, timedelta, timezone

from fastapi import HTTPException

from app.constants import (
    CRYPTO_DEFINITION,
    CRYPTO_TOLERANCE_MS,
    DAY_MS,
    DEFAULT_DAYS,
    DEFAULT_INTERVAL,
    DEFAULT_RANGE,
    DEFAULT_VS_CURRENCY,
    STOCK_DEFINITION,
)
from app.models.asset import AssetType
from app.models.quote import DailyChangeBasis, Quote
from app.repositories.coingecko import CoinGeckoClient
from app.repositories.http import UpstreamError
from app.repositories.yahoo import YahooClient
from app.utils import (
    as_float,
    iso_from_unix,
    parse_asset_id,
    percent_change,
)


def daily_change_info(asset_type: AssetType) -> tuple[DailyChangeBasis, str]:
    if asset_type == AssetType.stock:
        return DailyChangeBasis.previous_close, STOCK_DEFINITION
    return DailyChangeBasis.rolling_24h, CRYPTO_DEFINITION


class QuoteService:
    def __init__(self, yahoo: YahooClient, coingecko: CoinGeckoClient):
        self.yahoo = yahoo
        self.coingecko = coingecko

    def get_quote(
        self,
        asset_id: str,
        vs_currency: str = DEFAULT_VS_CURRENCY,
        days: int = DEFAULT_DAYS,
        interval: str = DEFAULT_INTERVAL,
        range_: str = DEFAULT_RANGE,
    ) -> Quote:
        asset_type, provider_id = parse_asset_id(asset_id)
        try:
            if asset_type == AssetType.stock:
                return self._stock_quote(provider_id, interval=interval, range_=range_)
            return self._crypto_quote(provider_id, vs_currency=vs_currency, days=days)
        except UpstreamError as exc:
            status = 404 if exc.status_code == 404 else 502
            raise HTTPException(status_code=status, detail=exc.message) from exc

    def _stock_quote(self, provider_id: str, interval: str, range_: str) -> Quote:
        chart = self.yahoo.get_chart(provider_id, interval=interval, range_=range_)
        meta = chart.get("meta") or {}
        latest = as_float(meta.get("regularMarketPrice"))
        latest_ts = as_float(meta.get("regularMarketTime"))
        offset = meta.get("gmtoffset")
        tz = timezone(timedelta(seconds=offset)) if isinstance(offset, (int, float)) else timezone.utc

        timestamps = chart.get("timestamp") or []
        closes = (((chart.get("indicators") or {}).get("quote") or [{}])[0].get("close")) or []
        bars: list[tuple[float, float]] = []
        for ts, close in zip(timestamps, closes):
            ts_value = as_float(ts)
            close_value = as_float(close)
            if ts_value is not None and close_value is not None:
                bars.append((ts_value, close_value))
        bars.sort()

        # A price we cannot date cannot be compared, so fall back to the last daily bar.
        if latest is None or latest_ts is None:
            latest_ts, latest = bars[-1] if bars else (None, None)

        previous = None
        previous_ts = None
        if latest_ts is not None:
            latest_date = datetime.fromtimestamp(latest_ts, tz=tz).date()
            for ts, close_value in bars:
                if datetime.fromtimestamp(ts, tz=tz).date() < latest_date:
                    previous_ts, previous = ts, close_value

        return Quote(
            latest_price=latest,
            previous_price=previous,
            daily_change_percent=percent_change(latest, previous),
            latest_dated=iso_from_unix(latest_ts),
            previous_dated=iso_from_unix(previous_ts),
            currency=meta.get("currency"),
            daily_change_basis=DailyChangeBasis.previous_close,
            daily_change_definition=STOCK_DEFINITION,
        )

    def _crypto_quote(self, coin_id: str, vs_currency: str, days: int) -> Quote:
        payload = self.coingecko.get_market_chart(coin_id, vs_currency=vs_currency, days=days)
        points: list[tuple[float, float]] = []
        for item in payload.get("prices") or []:
            if not isinstance(item, (list, tuple)) or len(item) < 2:
                continue
            timestamp = as_float(item[0])
            price = as_float(item[1])
            if timestamp is None or price is None:
                continue
            points.append((timestamp, price))
        points.sort()

        latest = points[-1][1] if points else None
        latest_ts = points[-1][0] if points else None
        previous = None
        previous_ts = None
        if latest_ts is not None and len(points) > 1:
            target = latest_ts - DAY_MS
            closest_ts, closest = min(points[:-1], key=lambda point: abs(point[0] - target))
            if abs(closest_ts - target) <= CRYPTO_TOLERANCE_MS:
                previous_ts, previous = closest_ts, closest

        return Quote(
            latest_price=latest,
            previous_price=previous,
            daily_change_percent=percent_change(latest, previous),
            latest_dated=iso_from_unix(latest_ts, millis=True),
            previous_dated=iso_from_unix(previous_ts, millis=True),
            currency=vs_currency.upper(),
            daily_change_basis=DailyChangeBasis.rolling_24h,
            daily_change_definition=CRYPTO_DEFINITION,
        )
