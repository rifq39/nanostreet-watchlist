from app.repositories.watchlists import WatchlistRepository
from tests.test_watchlists_items_add import _mock_known_assets, _watchlist


def _asset_ids(watchlist_id: int) -> list[str]:
    return [item.asset_id for item in WatchlistRepository().list_items(watchlist_id)]


def test_remove_item_deletes_only_that_asset(client, monkeypatch):
    _mock_known_assets(monkeypatch)
    watchlist_id = _watchlist(client)
    client.post(f"/watchlists/{watchlist_id}/items", json={"asset_id": "stock:AAPL"})
    client.post(f"/watchlists/{watchlist_id}/items", json={"asset_id": "crypto:ethereum"})

    response = client.delete(f"/watchlists/{watchlist_id}/items/stock:AAPL")
    assert response.status_code == 204
    assert response.content == b""
    assert _asset_ids(watchlist_id) == ["crypto:ethereum"]


def test_remove_item_keeps_eth_coin_when_eth_stock_is_removed(client, monkeypatch):
    _mock_known_assets(monkeypatch)
    watchlist_id = _watchlist(client)
    client.post(f"/watchlists/{watchlist_id}/items", json={"asset_id": "stock:ETH"})
    client.post(f"/watchlists/{watchlist_id}/items", json={"asset_id": "crypto:ethereum"})

    response = client.delete(f"/watchlists/{watchlist_id}/items/stock:ETH")
    assert response.status_code == 204
    assert _asset_ids(watchlist_id) == ["crypto:ethereum"]


def test_remove_item_accepts_brk_dot_b(client, monkeypatch):
    _mock_known_assets(monkeypatch)
    watchlist_id = _watchlist(client)
    client.post(f"/watchlists/{watchlist_id}/items", json={"asset_id": "stock:BRK.B"})

    response = client.delete(f"/watchlists/{watchlist_id}/items/stock:BRK.B")
    assert response.status_code == 204
    assert _asset_ids(watchlist_id) == []


def test_remove_item_returns_404_when_asset_missing(client, monkeypatch):
    _mock_known_assets(monkeypatch)
    watchlist_id = _watchlist(client)

    response = client.delete(f"/watchlists/{watchlist_id}/items/stock:AAPL")
    assert response.status_code == 404
    assert response.json()["detail"] == "Asset is not on this watchlist"


def test_remove_item_returns_404_when_watchlist_missing(client):
    response = client.delete("/watchlists/99/items/stock:AAPL")
    assert response.status_code == 404
    assert response.json()["detail"] == "Watchlist not found"
