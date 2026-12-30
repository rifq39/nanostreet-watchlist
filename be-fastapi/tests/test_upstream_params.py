from tests.conftest import load_fixture
from tests.test_watchlists_detail import watchlist_url  # noqa: F401


def test_search_endpoint_uses_default_yahoo_params(client, monkeypatch):
    captured = {}

    def fake_yahoo(provider, url, params=None):
        captured["params"] = params
        return load_fixture("yahoo-search-apple.json")

    monkeypatch.setattr("app.repositories.yahoo.get_json", fake_yahoo)
    monkeypatch.setattr(
        "app.repositories.coingecko.get_json",
        lambda provider, url, params=None: {"coins": []},
    )

    response = client.get("/search", params={"q": "apple"})
    assert response.status_code == 200
    assert captured["params"]["quotesCount"] == 10
    assert captured["params"]["newsCount"] == 0


def test_search_endpoint_forwards_yahoo_params(client, monkeypatch):
    captured = {}

    def fake_yahoo(provider, url, params=None):
        captured["params"] = params
        return load_fixture("yahoo-search-apple.json")

    monkeypatch.setattr("app.repositories.yahoo.get_json", fake_yahoo)
    monkeypatch.setattr(
        "app.repositories.coingecko.get_json",
        lambda provider, url, params=None: {"coins": []},
    )

    response = client.get("/search", params={"q": "apple", "quotes_count": 5, "news_count": 1})
    assert response.status_code == 200
    assert captured["params"]["quotesCount"] == 5
    assert captured["params"]["newsCount"] == 1


def _capture(monkeypatch, provider, fixture):
    captured = {}

    def fake_get_json(_provider, url, params=None):
        captured["params"] = params
        return load_fixture(fixture)

    monkeypatch.setattr(f"app.repositories.{provider}.get_json", fake_get_json)
    return captured


def test_detail_uses_default_params(client, watchlist_url, monkeypatch):
    coingecko = _capture(monkeypatch, "coingecko", "coingecko-market-chart-ethereum.json")
    yahoo = _capture(monkeypatch, "yahoo", "yahoo-chart-aapl.json")

    assert client.get(watchlist_url).status_code == 200
    assert coingecko["params"] == {"vs_currency": "usd", "days": 2}
    assert yahoo["params"] == {"interval": "1d", "range": "5d"}


def test_detail_forwards_vs_currency(client, watchlist_url, monkeypatch):
    coingecko = _capture(monkeypatch, "coingecko", "coingecko-market-chart-ethereum.json")

    response = client.get(watchlist_url, params={"vs_currency": "eur"})
    assert response.status_code == 200
    assert coingecko["params"] == {"vs_currency": "eur", "days": 2}
    assert response.json()["items"][0]["currency"] == "EUR"
