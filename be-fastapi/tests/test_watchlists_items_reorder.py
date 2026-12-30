import pytest

from tests.test_watchlists_items_add import _mock_known_assets, _watchlist

ORIGINAL = ["stock:AAPL", "crypto:ethereum", "stock:BRK-B"]


@pytest.fixture
def items_url(client, monkeypatch):
    _mock_known_assets(monkeypatch)
    url = f"/watchlists/{_watchlist(client)}/items"
    for asset_id in ORIGINAL:
        assert client.post(url, json={"asset_id": asset_id}).status_code == 201
    return url


def _saved_order(client, url):
    return [item["asset_id"] for item in client.get(url).json()]


def test_reorder_saves_new_order(client, items_url):
    new_order = ["stock:BRK-B", "stock:AAPL", "crypto:ethereum"]

    response = client.put(f"{items_url}/order", json={"asset_ids": new_order})
    assert response.status_code == 200
    assert [item["asset_id"] for item in response.json()] == new_order
    assert [item["position"] for item in response.json()] == [0, 1, 2]
    assert _saved_order(client, items_url) == new_order


def test_reorder_accepts_brk_dot_b(client, items_url):
    response = client.put(
        f"{items_url}/order",
        json={"asset_ids": ["stock:BRK.B", "stock:AAPL", "crypto:ethereum"]},
    )
    assert response.status_code == 200
    assert _saved_order(client, items_url)[0] == "stock:BRK-B"


def test_stale_reorder_does_not_drop_a_new_item(client, items_url):
    client.post(items_url, json={"asset_id": "stock:ETH"})

    response = client.put(f"{items_url}/order", json={"asset_ids": ORIGINAL[::-1]})
    assert response.status_code == 409
    assert _saved_order(client, items_url) == ORIGINAL + ["stock:ETH"]


def test_stale_reorder_does_not_restore_a_removed_item(client, items_url):
    client.delete(f"{items_url}/stock:AAPL")

    response = client.put(f"{items_url}/order", json={"asset_ids": ORIGINAL[::-1]})
    assert response.status_code == 409
    assert _saved_order(client, items_url) == ORIGINAL[1:]


def test_reorder_rejects_repeated_asset(client, items_url):
    response = client.put(f"{items_url}/order", json={"asset_ids": ORIGINAL + ["stock:BRK.B"]})
    assert response.status_code == 422
    assert _saved_order(client, items_url) == ORIGINAL


def test_reorder_returns_404_when_watchlist_missing(client):
    response = client.put("/watchlists/99/items/order", json={"asset_ids": []})
    assert response.status_code == 404
