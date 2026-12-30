from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from functools import partial
from itertools import zip_longest
from typing import Optional, Union

from app.constants import (
    COINGECKO_BATCH_SIZE,
    CRYPTO_DEFINITION,
    CRYPTO_TOLERANCE_MS,
    DAY_MS,
    DAY_SECONDS,
    DEFAULT_DAYS,
    DEFAULT_INTERVAL,
    DEFAULT_RANGE,
    DEFAULT_VS_CURRENCY,
    MAX_PARALLEL_QUOTES,
    STOCK_DEFINITION,
    YAHOO_BATCH_SIZE,
)
from app.models.asset import AssetType
from app.models.quote import DailyChangeBasis, Quote
from app.repositories.cache import TTLCache
from app.repositories.coingecko import CoinGeckoClient
from app.repositories.http import UpstreamError, expect_dict, expect_list
from app.repositories.yahoo import YahooClient
from app.utils import (
    as_float,
    as_price,
    as_text,
    as_timestamp,
    chunks,
    iso_from_unix,
    iso_to_unix,
    parse_asset_id,
    percent_change,
)


QuoteResult = Union[Quote, UpstreamError]


def daily_change_info(asset_type: AssetType) -> tuple[DailyChangeBasis, str]:
    if asset_type == AssetType.stock:
        return DailyChangeBasis.previous_close, STOCK_DEFINITION
    return DailyChangeBasis.rolling_24h, CRYPTO_DEFINITION


class QuoteService:
    def __init__(self, yahoo: YahooClient, coingecko: CoinGeckoClient, cache: Optional[TTLCache] = None):
        self.yahoo = yahoo
        self.coingecko = coingecko
        self.cache = cache or TTLCache(0)

    def get_quotes(self, asset_ids: list[str], vs_currency: str = DEFAULT_VS_CURRENCY) -> dict[str, QuoteResult]:
        """Quotes for many assets. A failed asset maps to its UpstreamError."""
        if not asset_ids:
            return {}
        with self.cache.load_lock:
            results: dict[str, QuoteResult] = {}
            missing: dict[AssetType, list[str]] = {AssetType.stock: [], AssetType.crypto: []}
            for asset_id in asset_ids:
                cached = self.cache.get((asset_id, vs_currency))
                if cached is None:
                    missing[parse_asset_id(asset_id)[0]].append(asset_id)
                else:
                    results[asset_id] = cached

            load = partial(self._load, vs_currency=vs_currency)
            with ThreadPoolExecutor(max_workers=2) as pool:
                for loaded in pool.map(lambda pair: load(*pair), missing.items()):
                    results.update(loaded)
                    for asset_id, result in loaded.items():
                        # Failures are not cached, so trying again reaches the provider.
                        if isinstance(result, Quote):
                            self.cache.set((asset_id, vs_currency), result)
            return results

    def _load(self, asset_type: AssetType, asset_ids: list[str], vs_currency: str) -> dict[str, QuoteResult]:
        size = YAHOO_BATCH_SIZE if asset_type == AssetType.stock else COINGECKO_BATCH_SIZE
        results: dict[str, QuoteResult] = {}
        for batch in chunks(asset_ids, size):
            if len(batch) > 1:
                results.update(self._load_batch(asset_type, batch, vs_currency))
            rest = [asset_id for asset_id in batch if asset_id not in results]
            if rest:
                with ThreadPoolExecutor(max_workers=MAX_PARALLEL_QUOTES) as pool:
                    results.update(zip(rest, pool.map(partial(self._try_quote, vs_currency=vs_currency), rest)))
        return results

    def _load_batch(self, asset_type: AssetType, asset_ids: list[str], vs_currency: str) -> dict[str, QuoteResult]:
        """Assets left out of the result are fetched one by one afterwards."""
        ids = {asset_id: parse_asset_id(asset_id)[1] for asset_id in asset_ids}
        try:
            if asset_type == AssetType.stock:
                rows = self.yahoo.get_charts(list(ids.values()))
                parse = self._quote_from_chart
            else:
                rows = self.coingecko.get_markets(list(ids.values()), vs_currency=vs_currency)
                parse = partial(self._quote_from_market, vs_currency=vs_currency)
        except UpstreamError as exc:
            if exc.overloaded:
                return {asset_id: exc for asset_id in asset_ids}
            return {}

        results: dict[str, QuoteResult] = {}
        for asset_id, provider_id in ids.items():
            row = rows.get(provider_id)
            if row is None:
                continue
            try:
                quote = parse(row)
            except UpstreamError:
                continue
            if quote is not None and quote.latest_price is not None:
                results[asset_id] = quote
        return results

    def _try_quote(self, asset_id: str, vs_currency: str) -> QuoteResult:
        try:
            return self.get_quote(asset_id, vs_currency=vs_currency)
        except UpstreamError as exc:
            return exc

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
        return self._quote_from_chart(self.yahoo.get_chart(provider_id, interval=interval, range_=range_))

    def _quote_from_chart(self, chart: dict) -> Quote:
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

    def _quote_from_market(self, row: dict, vs_currency: str) -> Optional[Quote]:
        """None when the row is incomplete, so the per-coin chart is tried instead."""
        latest = as_price(row.get("current_price"))
        change = as_float(row.get("price_change_percentage_24h"))
        latest_ts = iso_to_unix(row.get("last_updated"))
        if latest is None or change is None or change <= -100 or latest_ts is None:
            return None
        # CoinGecko's absolute change does not always match its percentage,
        # so derive the previous price from the percentage.
        previous = as_price(latest / (1 + change / 100))
        if previous is None:
            return None
        return Quote(
            latest_price=latest,
            previous_price=previous,
            daily_change_percent=percent_change(latest, previous),
            latest_dated=iso_from_unix(latest_ts),
            previous_dated=iso_from_unix(latest_ts - DAY_SECONDS),
            currency=vs_currency.upper(),
            daily_change_basis=DailyChangeBasis.rolling_24h,
            daily_change_definition=CRYPTO_DEFINITION,
        )
