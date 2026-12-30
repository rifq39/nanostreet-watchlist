from app.repositories.coingecko import CoinGeckoClient
from app.repositories.http import UpstreamError
from app.repositories.yahoo import YahooClient
from app.services.search_service import SearchService
from tests.conftest import load_fixture


def search_service() -> SearchService:
    return SearchService(YahooClient(), CoinGeckoClient())


def test_search_eth_returns_coin_results(monkeypatch):
    coins = load_fixture("coingecko-search-eth.json")
    monkeypatch.setattr(
        "app.repositories.yahoo.get_json",
        lambda provider, url, params=None: {"quotes": []},
    )
    monkeypatch.setattr(
        "app.repositories.coingecko.get_json",
        lambda provider, url, params=None: coins,
    )

    response = search_service().search("eth")
    ethereum = next(item for item in response.results if item.id == "crypto:ethereum")
    assert ethereum.type.value == "crypto"
    assert ethereum.symbol == "ETH"
    assert ethereum.name == "Ethereum"
    assert ethereum.provider_id == "ethereum"


def test_search_eth_keeps_coin_and_stock_apart(monkeypatch):
    coins = load_fixture("coingecko-search-eth.json")
    stock = {
        "quotes": [
            {
                "symbol": "ETH",
                "quoteType": "ETF",
                "shortname": "Grayscale Ethereum Mini Trust ETF",
                "longname": "Grayscale Ethereum Mini Trust ETF",
                "exchDisp": "NYSEArca",
            }
        ]
    }
    monkeypatch.setattr(
        "app.repositories.yahoo.get_json",
        lambda provider, url, params=None: stock,
    )
    monkeypatch.setattr(
        "app.repositories.coingecko.get_json",
        lambda provider, url, params=None: coins,
    )

    response = search_service().search("eth")
    ids = {item.id for item in response.results}
    assert "crypto:ethereum" in ids
    assert "stock:ETH" in ids


def test_search_keeps_yahoo_results_when_coingecko_fails(monkeypatch):
    monkeypatch.setattr(
        "app.repositories.yahoo.get_json",
        lambda provider, url, params=None: load_fixture("yahoo-search-apple.json"),
    )

    def fail_coingecko(provider, url, params=None):
        raise UpstreamError("coingecko", "coingecko returned HTTP 429", status_code=429)

    monkeypatch.setattr("app.repositories.coingecko.get_json", fail_coingecko)

    response = search_service().search("apple")
    assert any(item.id == "stock:AAPL" for item in response.results)
    assert response.provider_errors[0].provider == "coingecko"


def test_crypto_search_endpoint(client, monkeypatch):
    monkeypatch.setattr(
        "app.repositories.yahoo.get_json",
        lambda provider, url, params=None: {"quotes": []},
    )
    monkeypatch.setattr(
        "app.repositories.coingecko.get_json",
        lambda provider, url, params=None: load_fixture("coingecko-search-eth.json"),
    )
    response = client.get("/search", params={"q": "eth"})
    assert response.status_code == 200
    body = response.json()
    assert any(item["id"] == "crypto:ethereum" for item in body["results"])
