import httpx
import pytest

from app.repositories.http import get_json
from tests.conftest import load_fixture
from tests.test_watchlists_detail import _serve, watchlist_url  # noqa: F401


def _fail_over_http(monkeypatch, provider, outcome):
    """Run the real HTTP code for one provider and make its request fail."""
    monkeypatch.setattr(f"app.repositories.{provider}.get_json", get_json)

    def fake_get(url, **kwargs):
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    monkeypatch.setattr(httpx, "get", fake_get)


def _items(client, url):
    response = client.get(url)
    assert response.status_code == 200
    items = response.json()["items"]
    assert [item["asset_id"] for item in items] == ["crypto:ethereum", "stock:AAPL"]
    return items


def _assert_failed(item, provider, reason):
    assert item["name"] and item["symbol"]
    assert item["latest_price"] is None
    assert item["previous_price"] is None
    assert item["daily_change_percent"] is None
    assert item["error"]["provider"] == provider
    assert reason in item["error"]["message"]


def _assert_priced(item):
    assert item["latest_price"] is not None
    assert item["daily_change_percent"] is not None
    assert item["error"] is None


def test_yahoo_failure_keeps_whole_watchlist(client, watchlist_url, monkeypatch):
    _fail_over_http(monkeypatch, "yahoo", httpx.Response(429))

    coin, stock = _items(client, watchlist_url)
    _assert_failed(stock, "yahoo", "HTTP 429")
    _assert_priced(coin)


def test_coingecko_failure_keeps_whole_watchlist(client, watchlist_url, monkeypatch):
    _fail_over_http(monkeypatch, "coingecko", httpx.ReadTimeout("slow"))

    coin, stock = _items(client, watchlist_url)
    _assert_failed(coin, "coingecko", "timed out")
    _assert_priced(stock)


def test_both_providers_failing_is_not_an_empty_watchlist(client, watchlist_url, monkeypatch):
    _fail_over_http(monkeypatch, "yahoo", httpx.ConnectError("unreachable"))
    _fail_over_http(monkeypatch, "coingecko", httpx.ConnectError("unreachable"))

    coin, stock = _items(client, watchlist_url)
    _assert_failed(coin, "coingecko", "unreachable")
    _assert_failed(stock, "yahoo", "unreachable")


@pytest.mark.parametrize(
    "body, reason",
    [
        (httpx.Response(200, text="<html>oops</html>"), "invalid JSON"),
        (httpx.Response(200, json=["oops"]), "unexpected data"),
        (httpx.Response(200, json={"status": {"error_code": 429}}), "unexpected data"),
        (httpx.Response(200, json={"prices": "oops"}), "unexpected data"),
    ],
)
def test_unreadable_coingecko_body_only_affects_that_item(client, watchlist_url, monkeypatch, body, reason):
    _fail_over_http(monkeypatch, "coingecko", body)

    coin, stock = _items(client, watchlist_url)
    _assert_failed(coin, "coingecko", reason)
    _assert_priced(stock)


@pytest.mark.parametrize(
    "body, reason",
    [
        ({"chart": "oops"}, "unexpected data"),
        ({"chart": {"result": [{"indicators": {"quote": ["oops"]}}]}}, "unexpected data"),
        ({"chart": {"result": None, "error": {"code": "Internal", "description": "try later"}}}, "try later"),
    ],
)
def test_unreadable_yahoo_body_only_affects_that_item(client, watchlist_url, monkeypatch, body, reason):
    _serve(monkeypatch, yahoo=body)

    coin, stock = _items(client, watchlist_url)
    _assert_failed(stock, "yahoo", reason)
    _assert_priced(coin)


def test_odd_optional_yahoo_fields_are_ignored(client, watchlist_url, monkeypatch):
    chart = load_fixture("yahoo-chart-aapl.json")
    chart["chart"]["result"][0]["meta"].update(currency=840, gmtoffset=10**12)
    _serve(monkeypatch, yahoo=chart)

    _, stock = _items(client, watchlist_url)
    assert stock["currency"] is None
    _assert_priced(stock)
