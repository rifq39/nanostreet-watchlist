import pytest

from tests.conftest import load_fixture
from tests.test_watchlists_detail import HOUR_MS, NOW_MS, _serve, watchlist_url  # noqa: F401

PRICE_FIELDS = ("latest_price", "previous_price", "daily_change_percent", "latest_dated", "previous_dated")


def _items(client, url):
    response = client.get(url)
    assert response.status_code == 200
    return response.json()["items"]


def _apple():
    chart = load_fixture("yahoo-chart-aapl.json")
    return chart, chart["chart"]["result"][0]


@pytest.mark.parametrize("bad", [None, "n/a", False, 0, float("nan"), float("inf")])
def test_unusable_price_is_null(client, watchlist_url, monkeypatch, bad):
    _serve(monkeypatch, coingecko={"prices": [[NOW_MS - 24 * HOUR_MS, bad], [NOW_MS, 110]]})

    coin, _ = _items(client, watchlist_url)
    assert coin["latest_price"] == 110
    assert coin["previous_price"] is None
    assert coin["previous_dated"] is None
    assert coin["daily_change_percent"] is None


def test_unchanged_price_is_a_real_zero_percent(client, watchlist_url, monkeypatch):
    _serve(monkeypatch, coingecko={"prices": [[NOW_MS - 24 * HOUR_MS, 100], [NOW_MS, 100]]})

    coin, _ = _items(client, watchlist_url)
    assert coin["daily_change_percent"] == 0


def test_tiny_coin_price_is_kept(client, watchlist_url, monkeypatch):
    _serve(monkeypatch, coingecko={"prices": [[NOW_MS - 24 * HOUR_MS, 1e-10], [NOW_MS, 2e-10]]})

    coin, _ = _items(client, watchlist_url)
    assert coin["latest_price"] == 2e-10
    assert coin["daily_change_percent"] == pytest.approx(100)


def test_stock_without_any_price_is_all_null(client, watchlist_url, monkeypatch):
    chart, result = _apple()
    result["meta"]["regularMarketPrice"] = None
    result["indicators"]["quote"][0]["close"] = [None] * 5
    _serve(monkeypatch, yahoo=chart)

    _, stock = _items(client, watchlist_url)
    assert all(stock[field] is None for field in PRICE_FIELDS)


def test_missing_previous_close_does_not_use_an_older_day(client, watchlist_url, monkeypatch):
    chart, result = _apple()
    result["indicators"]["quote"][0]["close"][-2] = None
    _serve(monkeypatch, yahoo=chart)

    _, stock = _items(client, watchlist_url)
    assert stock["latest_price"] == 343.4
    assert stock["previous_price"] is None
    assert stock["previous_dated"] is None
    assert stock["daily_change_percent"] is None


@pytest.mark.parametrize("bad", [0, 1e20])
def test_unusable_timestamp_is_null(client, watchlist_url, monkeypatch, bad):
    _serve(monkeypatch, coingecko={"prices": [[bad, 110]]})

    coin, _ = _items(client, watchlist_url)
    assert all(coin[field] is None for field in PRICE_FIELDS)
