from datetime import datetime, timezone

import pytest

from app.repositories.http import UpstreamError
from tests.conftest import load_fixture
from tests.test_watchlists_items_add import _mock_known_assets, _watchlist

HOUR_MS = 60 * 60 * 1000
NOW_MS = 1_798_600_000_000


def _iso(ms):
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).isoformat()


def _serve(monkeypatch, yahoo=None, coingecko=None):
    if yahoo is not None:
        monkeypatch.setattr("app.repositories.yahoo.get_json", lambda *a, **k: yahoo)
    if coingecko is not None:
        monkeypatch.setattr("app.repositories.coingecko.get_json", lambda *a, **k: coingecko)


@pytest.fixture
def watchlist_url(client, monkeypatch):
    _mock_known_assets(monkeypatch)
    url = f"/watchlists/{_watchlist(client)}"
    for asset_id in ("crypto:ethereum", "stock:AAPL"):
        assert client.post(f"{url}/items", json={"asset_id": asset_id}).status_code == 201
    _serve(
        monkeypatch,
        yahoo=load_fixture("yahoo-chart-aapl.json"),
        coingecko=load_fixture("coingecko-market-chart-ethereum.json"),
    )
    return url


def test_detail_returns_dated_prices_in_saved_order(client, watchlist_url):
    response = client.get(watchlist_url)
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "Tech"
    assert [item["asset_id"] for item in body["items"]] == ["crypto:ethereum", "stock:AAPL"]

    for item in body["items"]:
        assert item["type"] in ("stock", "crypto")
        assert item["latest_price"] is not None
        assert item["previous_price"] is not None
        assert item["daily_change_percent"] is not None
        assert item["previous_dated"] < item["latest_dated"]
        assert item["daily_change_definition"]
        assert item["error"] is None


def test_stock_change_uses_previous_session_close(client, watchlist_url):
    stock = client.get(watchlist_url).json()["items"][1]
    assert stock["daily_change_basis"] == "previous_close"
    assert stock["latest_price"] == 343.4
    assert stock["previous_price"] == pytest.approx(343.76)
    assert stock["latest_dated"].startswith("2026-12-29")
    assert stock["previous_dated"].startswith("2026-12-28")
    # Yahoo reports -0.105% for the same session.
    assert stock["daily_change_percent"] == pytest.approx(-0.105, abs=0.001)


def test_stock_without_latest_price_compares_last_two_closes(client, watchlist_url, monkeypatch):
    chart = load_fixture("yahoo-chart-aapl.json")
    del chart["chart"]["result"][0]["meta"]["regularMarketPrice"]
    _serve(monkeypatch, yahoo=chart)

    stock = client.get(watchlist_url).json()["items"][1]
    assert stock["latest_price"] == pytest.approx(343.4)
    assert stock["previous_price"] == pytest.approx(343.76)


def test_crypto_change_uses_price_24_hours_earlier(client, watchlist_url, monkeypatch):
    prices = [[NOW_MS - 30 * HOUR_MS, 50], [NOW_MS - 24 * HOUR_MS, 100], [NOW_MS, 110]]
    _serve(monkeypatch, coingecko={"prices": prices})

    coin = client.get(watchlist_url).json()["items"][0]
    assert coin["daily_change_basis"] == "rolling_24h"
    assert coin["latest_price"] == 110
    assert coin["previous_price"] == 100
    assert coin["daily_change_percent"] == pytest.approx(10)
    assert coin["latest_dated"] == _iso(NOW_MS)
    assert coin["previous_dated"] == _iso(NOW_MS - 24 * HOUR_MS)


def test_crypto_with_short_history_has_no_daily_change(client, watchlist_url, monkeypatch):
    _serve(monkeypatch, coingecko={"prices": [[NOW_MS - 3 * HOUR_MS, 100], [NOW_MS, 110]]})

    coin = client.get(watchlist_url).json()["items"][0]
    assert coin["latest_price"] == 110
    assert coin["previous_price"] is None
    assert coin["previous_dated"] is None
    assert coin["daily_change_percent"] is None


def test_missing_price_is_null_not_zero(client, watchlist_url, monkeypatch):
    _serve(monkeypatch, coingecko={"prices": [[NOW_MS, None]]})

    coin = client.get(watchlist_url).json()["items"][0]
    assert coin["latest_price"] is None
    assert coin["previous_price"] is None
    assert coin["daily_change_percent"] is None
    assert coin["error"] is None


def test_detail_keeps_item_when_its_quote_fails(client, watchlist_url, monkeypatch):
    def fail(*args, **kwargs):
        raise UpstreamError("coingecko", "coingecko returned HTTP 429", status_code=429)

    monkeypatch.setattr("app.repositories.coingecko.get_json", fail)
    coin, stock = client.get(watchlist_url).json()["items"]
    assert coin["latest_price"] is None
    assert coin["error"]["provider"] == "coingecko"
    assert stock["latest_price"] == 343.4


def test_detail_of_empty_watchlist(client):
    body = client.get(f"/watchlists/{_watchlist(client)}").json()
    assert body["items"] == []


def test_detail_returns_404_when_watchlist_missing(client):
    assert client.get("/watchlists/99").status_code == 404
