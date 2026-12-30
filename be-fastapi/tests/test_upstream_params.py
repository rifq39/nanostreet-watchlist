from app.repositories.coingecko import CoinGeckoClient
from app.repositories.yahoo import YahooClient
from tests.conftest import load_fixture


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


def test_crypto_quote_endpoint_uses_default_params(client, monkeypatch):
    captured = {}

    def fake_get_json(provider, url, params=None):
        captured["url"] = url
        captured["params"] = params
        return load_fixture("coingecko-market-chart-ethereum.json")

    monkeypatch.setattr("app.repositories.coingecko.get_json", fake_get_json)
    response = client.get("/quotes/crypto:ethereum")
    assert response.status_code == 200
    assert captured["params"] == {"vs_currency": "usd", "days": 2}
    body = response.json()
    assert body["id"] == "crypto:ethereum"
    assert body["latest_price"] is not None
    assert body["previous_price"] is not None
    assert body["daily_change_percent"] is not None


def test_crypto_quote_endpoint_forwards_params(client, monkeypatch):
    captured = {}

    def fake_get_json(provider, url, params=None):
        captured["params"] = params
        return load_fixture("coingecko-market-chart-ethereum.json")

    monkeypatch.setattr("app.repositories.coingecko.get_json", fake_get_json)
    response = client.get(
        "/quotes/crypto:ethereum",
        params={"vs_currency": "eur", "days": 7},
    )
    assert response.status_code == 200
    assert captured["params"] == {"vs_currency": "eur", "days": 7}
    assert response.json()["currency"] == "EUR"


def test_stock_quote_endpoint_uses_default_params(client, monkeypatch):
    captured = {}

    def fake_get_json(provider, url, params=None):
        captured["params"] = params
        return load_fixture("yahoo-chart-aapl.json")

    monkeypatch.setattr("app.repositories.yahoo.get_json", fake_get_json)
    response = client.get("/quotes/stock:AAPL")
    assert response.status_code == 200
    assert captured["params"] == {"interval": "1d", "range": "5d"}
    body = response.json()
    assert body["id"] == "stock:AAPL"
    assert body["latest_price"] == 343.4
    assert body["previous_price"] == 343.760009765625
    assert body["daily_change_percent"] is not None


def test_stock_quote_endpoint_forwards_params(client, monkeypatch):
    captured = {}

    def fake_get_json(provider, url, params=None):
        captured["params"] = params
        return load_fixture("yahoo-chart-aapl.json")

    monkeypatch.setattr("app.repositories.yahoo.get_json", fake_get_json)
    response = client.get("/quotes/stock:AAPL", params={"interval": "1d", "range": "1mo"})
    assert response.status_code == 200
    assert captured["params"] == {"interval": "1d", "range": "1mo"}


def test_quote_missing_price_is_null_not_zero(client, monkeypatch):
    monkeypatch.setattr(
        "app.repositories.coingecko.get_json",
        lambda provider, url, params=None: {"prices": [[1798605680000, None]]},
    )
    response = client.get("/quotes/crypto:ethereum")
    assert response.status_code == 200
    body = response.json()
    assert body["latest_price"] is None
    assert body["previous_price"] is None
    assert body["daily_change_percent"] is None


def test_client_chart_defaults_match_endpoint_defaults(monkeypatch):
    captured = {}

    def fake_get_json(provider, url, params=None):
        captured["params"] = params
        return {"prices": []}

    monkeypatch.setattr("app.repositories.coingecko.get_json", fake_get_json)
    CoinGeckoClient(base_url="https://example.test").get_market_chart("ethereum")
    assert captured["params"] == {"vs_currency": "usd", "days": 2}

    def fake_yahoo(provider, url, params=None):
        captured["params"] = params
        return {"chart": {"result": [{"meta": {"symbol": "AAPL"}}]}}

    monkeypatch.setattr("app.repositories.yahoo.get_json", fake_yahoo)
    YahooClient(base_url="https://example.test").get_chart("AAPL")
    assert captured["params"] == {"interval": "1d", "range": "5d"}
