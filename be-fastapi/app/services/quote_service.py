from datetime import date, datetime, timedelta, timezone
from itertools import zip_longest
from typing import Optional

from app.constants import (
    CRYPTO_DEFINITION,
    CRYPTO_TOLERANCE_MS,
    DAY_MS,
    DAY_SECONDS,
    DEFAULT_DAYS,
    DEFAULT_INTERVAL,
    DEFAULT_RANGE,
    DEFAULT_VS_CURRENCY,
    STOCK_DEFINITION,
)
from app.models.asset import AssetType
from app.models.quote import DailyChangeBasis, Quote
from app.repositories.coingecko import CoinGeckoClient
from app.repositories.http import expect_dict, expect_list
from app.repositories.yahoo import YahooClient
from app.utils import (
    as_float,
    as_price,
    as_text,
    as_timestamp,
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
        """Raises UpstreamError when the provider fails or sends unreadable data."""
        asset_type, provider_id = parse_asset_id(asset_id)
        if asset_type == AssetType.stock:
            return self._stock_quote(provider_id, interval=interval, range_=range_)
        return self._crypto_quote(provider_id, vs_currency=vs_currency, days=days)

    def _stock_quote(self, provider_id: str, interval: str, range_: str) -> Quote:
        chart = self.yahoo.get_chart(provider_id, interval=interval, range_=range_)
        meta = expect_dict("yahoo", chart.get("meta"))
        latest = as_price(meta.get("regularMarketPrice"))
        latest_ts = as_timestamp(meta.get("regularMarketTime"))
        offset = as_float(meta.get("gmtoffset"))
        tz = timezone(timedelta(seconds=offset)) if offset and abs(offset) < DAY_SECONDS else timezone.utc

        timestamps = expect_list("yahoo", chart.get("timestamp"))
        indicators = expect_dict("yahoo", chart.get("indicators"))
        quotes = expect_list("yahoo", indicators.get("quote"))
        closes = expect_list("yahoo", expect_dict("yahoo", quotes[0]).get("close")) if quotes else []

        # One (timestamp, close) per trading day. Days without a close are kept.
        sessions: dict[date, tuple[float, Optional[float]]] = {}
        bars = []
        for ts, close in zip_longest(timestamps, closes):
            ts_value = as_timestamp(ts)
            if ts_value is not None:
                bars.append((ts_value, as_price(close)))
        for ts_value, close_value in sorted(bars, key=lambda bar: bar[0]):
            day = datetime.fromtimestamp(ts_value, tz=tz).date()
            if close_value is not None or day not in sessions:
                sessions[day] = (ts_value, close_value)

        # A price we cannot date cannot be compared, so fall back to the last priced day.
        if latest is None or latest_ts is None:
            priced = [bar for bar in sessions.values() if bar[1] is not None]
            latest_ts, latest = priced[-1] if priced else (None, None)

        previous = None
        previous_ts = None
        if latest_ts is not None:
            latest_date = datetime.fromtimestamp(latest_ts, tz=tz).date()
            earlier = [day for day in sessions if day < latest_date]
            if earlier:
                # If that day's close is missing, an older one would not be a daily change.
                ts_value, close_value = sessions[max(earlier)]
                if close_value is not None:
                    previous_ts, previous = ts_value, close_value

        return Quote(
            latest_price=latest,
            previous_price=previous,
            daily_change_percent=percent_change(latest, previous),
            latest_dated=iso_from_unix(latest_ts),
            previous_dated=iso_from_unix(previous_ts),
            currency=as_text(meta.get("currency")),
            daily_change_basis=DailyChangeBasis.previous_close,
            daily_change_definition=STOCK_DEFINITION,
        )

    def _crypto_quote(self, coin_id: str, vs_currency: str, days: int) -> Quote:
        payload = self.coingecko.get_market_chart(coin_id, vs_currency=vs_currency, days=days)
        points: list[tuple[float, float]] = []
        for item in expect_list("coingecko", payload.get("prices")):
            if not isinstance(item, (list, tuple)) or len(item) < 2:
                continue
            timestamp = as_timestamp(item[0], millis=True)
            price = as_price(item[1])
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
