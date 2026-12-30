from app.repositories.http import UpstreamError
from tests.conftest import load_fixture


def _watchlist(client) -> int:
    return client.post("/watchlists", json={"name": "Tech"}).json()["id"]


def _mock_known_assets(monkeypatch):
    apple_chart = load_fixture("yahoo-chart-aapl.json")

    def fake_yahoo(provider, url, params=None):
        if "/v8/finance/chart/AAPL" in url:
            return apple_chart
        if "/v8/finance/chart/ETH" in url:
            return {
                "chart": {
                    "result": [
                        {
                            "meta": {
                                "symbol": "ETH",
                                "longName": "Grayscale Ethereum Mini Trust ETF",
                                "shortName": "Grayscale Ethereum Mini Trust ETF",
                                "fullExchangeName": "NYSEArca",
                            }
                        }
                    ]
                }
            }
        if "/v8/finance/chart/BRK-B" in url:
            return {
                "chart": {
                    "result": [
                        {
                            "meta": {
                                "symbol": "BRK-B",
                                "longName": "Berkshire Hathaway Inc.",
                                "shortName": "Berkshire Hathaway Inc.",
                            }
                        }
                    ]
                }
            }
        return {"chart": {"result": None}}

    def fake_coingecko(provider, url, params=None):
        if url.endswith("/coins/ethereum"):
            return {"id": "ethereum", "symbol": "eth", "name": "Ethereum"}
        raise UpstreamError("coingecko", "coingecko returned HTTP 404", status_code=404)

    monkeypatch.setattr("app.repositories.yahoo.get_json", fake_yahoo)
    monkeypatch.setattr("app.repositories.coingecko.get_json", fake_coingecko)


def test_add_item_stores_stock_from_asset_id(client, monkeypatch):
    _mock_known_assets(monkeypatch)
    watchlist_id = _watchlist(client)

    response = client.post(
        f"/watchlists/{watchlist_id}/items",
        json={"asset_id": "stock:AAPL"},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["asset_id"] == "stock:AAPL"
    assert body["type"] == "stock"
    assert body["symbol"] == "AAPL"
    assert body["name"] == "Apple Inc."
    assert body["position"] == 0


def test_add_item_rejects_duplicate_asset(client, monkeypatch):
    _mock_known_assets(monkeypatch)
    watchlist_id = _watchlist(client)
    first = client.post(f"/watchlists/{watchlist_id}/items", json={"asset_id": "stock:AAPL"})
    assert first.status_code == 201

    second = client.post(f"/watchlists/{watchlist_id}/items", json={"asset_id": "stock:AAPL"})
    assert second.status_code == 409
    assert second.json()["detail"] == "Asset is already on this watchlist"


def test_add_item_treats_eth_coin_and_eth_stock_as_different(client, monkeypatch):
    _mock_known_assets(monkeypatch)
    watchlist_id = _watchlist(client)

    stock = client.post(f"/watchlists/{watchlist_id}/items", json={"asset_id": "stock:ETH"})
    coin = client.post(f"/watchlists/{watchlist_id}/items", json={"asset_id": "crypto:ethereum"})
    assert stock.status_code == 201
    assert coin.status_code == 201
    assert stock.json()["asset_id"] == "stock:ETH"
    assert coin.json()["asset_id"] == "crypto:ethereum"
    assert coin.json()["symbol"] == "ETH"


def test_add_item_rejects_unknown_asset(client, monkeypatch):
    _mock_known_assets(monkeypatch)
    watchlist_id = _watchlist(client)

    stock = client.post(
        f"/watchlists/{watchlist_id}/items",
        json={"asset_id": "stock:NOTAREAL"},
    )
    coin = client.post(
        f"/watchlists/{watchlist_id}/items",
        json={"asset_id": "crypto:not-a-coin"},
    )
    assert stock.status_code == 404
    assert coin.status_code == 404
    assert stock.json()["detail"] == "Unknown asset"


def test_add_item_saves_brk_dot_b_as_display_symbol(client, monkeypatch):
    _mock_known_assets(monkeypatch)
    watchlist_id = _watchlist(client)

    response = client.post(
        f"/watchlists/{watchlist_id}/items",
        json={"asset_id": "stock:BRK.B"},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["asset_id"] == "stock:BRK-B"
    assert body["provider_id"] == "BRK-B"
    assert body["symbol"] == "BRK.B"


def test_add_item_returns_404_when_watchlist_missing(client, monkeypatch):
    _mock_known_assets(monkeypatch)
    response = client.post("/watchlists/99/items", json={"asset_id": "stock:AAPL"})
    assert response.status_code == 404
    assert response.json()["detail"] == "Watchlist not found"
