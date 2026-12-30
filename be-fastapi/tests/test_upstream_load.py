import httpx
import pytest

from app import deps
from app.measure_upstream import COINS, STOCKS
from app.models.asset import Asset, AssetType
from app.repositories.watchlists import WatchlistRepository
from tests.conftest import load_fixture


class FakeUpstream:
    def __init__(self):
        self.calls = []
        self.batch_status = 200
        self.chart = load_fixture("yahoo-chart-aapl.json")
        self.market_chart = load_fixture("coingecko-market-chart-ethereum.json")

    def get(self, url, params=None, **kwargs):
        self.calls.append(url)
        if url.endswith("/v7/finance/spark"):
            if self.batch_status != 200:
                return httpx.Response(self.batch_status)
            symbols = params["symbols"].split(",")
            assert len(symbols) <= 20
            rows = [{"symbol": s, "response": self.chart["chart"]["result"]} for s in symbols]
            return httpx.Response(200, json={"spark": {"result": rows, "error": None}})
        if url.endswith("/coins/markets"):
            if self.batch_status != 200:
                return httpx.Response(self.batch_status)
            rows = [
                {
                    "id": coin,
                    "current_price": 110,
                    "price_change_percentage_24h": 10,
                    "last_updated": "2026-12-30T08:00:00.000Z",
                }
                for coin in params["ids"].split(",")
            ]
            return httpx.Response(200, json=rows)
        if "/v8/finance/chart/" in url:
            return httpx.Response(200, json=self.chart)
        if url.endswith("/market_chart"):
            return httpx.Response(200, json=self.market_chart)
        return httpx.Response(404)


@pytest.fixture
def upstream(monkeypatch):
    fake = FakeUpstream()
    monkeypatch.setattr(httpx, "get", fake.get)
    monkeypatch.setattr(deps.quote_cache, "ttl_seconds", 60)
    return fake


@pytest.fixture
def big_watchlist(client):
    repository = WatchlistRepository()
    watchlist_id = repository.create("Big").id
    assets = [(AssetType.stock, s) for s in STOCKS] + [(AssetType.crypto, c) for c in COINS]
    for kind, provider_id in assets:
        asset = Asset(id=f"{kind.value}:{provider_id}", type=kind, symbol=provider_id, name=provider_id, provider_id=provider_id)
        repository.add_item(watchlist_id, asset)
    return f"/watchlists/{watchlist_id}"


def test_thirty_assets_take_two_requests_then_none(client, upstream, big_watchlist):
    first = client.get(big_watchlist).json()["items"]
    assert len(first) == 30
    assert all(item["latest_price"] is not None for item in first)
    assert len(upstream.calls) == 2

    second = client.get(big_watchlist).json()["items"]
    assert second == first
    assert len(upstream.calls) == 2

    coin = first[-1]
    assert coin["previous_price"] == pytest.approx(100)
    assert coin["daily_change_percent"] == pytest.approx(10)
    assert coin["previous_dated"] == "2026-12-29T08:00:00+00:00"


def test_expired_prices_are_fetched_again(client, upstream, big_watchlist, monkeypatch):
    now = [0.0]
    monkeypatch.setattr(deps.quote_cache, "clock", lambda: now[0])
    client.get(big_watchlist)
    now[0] = 61
    client.get(big_watchlist)
    assert len(upstream.calls) == 4


def test_rate_limit_is_not_hammered_or_cached(client, upstream, big_watchlist):
    upstream.batch_status = 429
    items = client.get(big_watchlist).json()["items"]
    assert len(items) == 30
    assert all("HTTP 429" in item["error"]["message"] for item in items)
    assert len(upstream.calls) == 2

    upstream.batch_status = 200
    items = client.get(big_watchlist).json()["items"]
    assert all(item["error"] is None for item in items)


def test_missing_batch_endpoints_fall_back_to_single_requests(client, upstream, big_watchlist):
    upstream.batch_status = 404
    items = client.get(big_watchlist).json()["items"]
    assert all(item["latest_price"] is not None for item in items)
    assert len(upstream.calls) == 32


def test_search_pages_reuse_upstream_results(client, monkeypatch):
    monkeypatch.setattr(deps.search_cache, "ttl_seconds", 60)
    calls = []

    def fake_get(url, params=None, **kwargs):
        calls.append(url)
        name = "yahoo-search-apple.json" if "yahoo" in url else "coingecko-search-eth.json"
        return httpx.Response(200, json=load_fixture(name))

    monkeypatch.setattr(httpx, "get", fake_get)
    client.get("/search", params={"q": "apple", "limit": 5})
    client.get("/search", params={"q": "apple", "limit": 5, "offset": 5})
    assert len(calls) == 2
