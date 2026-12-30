from tests.test_watchlists_items_add import _mock_known_assets, _watchlist


def test_list_watchlists_empty(client):
    response = client.get("/watchlists")
    assert response.status_code == 200
    assert response.json() == []


def test_list_watchlists_returns_newest_first(client):
    first = client.post("/watchlists", json={"name": "Tech"}).json()
    second = client.post("/watchlists", json={"name": "Income"}).json()

    response = client.get("/watchlists")
    assert response.status_code == 200
    body = response.json()
    assert [item["id"] for item in body] == [second["id"], first["id"]]
    assert [item["name"] for item in body] == ["Income", "Tech"]


def test_list_watchlists_includes_saved_items(client, monkeypatch):
    _mock_known_assets(monkeypatch)
    filled = _watchlist(client)
    _watchlist(client)
    client.post(f"/watchlists/{filled}/items", json={"asset_id": "stock:BRK-B"})

    second, first = client.get("/watchlists").json()
    assert [item["symbol"] for item in first["items"]] == ["BRK.B"]
    assert second["items"] == []


def test_list_watchlists_pages_without_skipping_after_a_delete(client):
    ids = [client.post("/watchlists", json={"name": f"List {n}"}).json()["id"] for n in range(5)]

    page = client.get("/watchlists", params={"limit": 2}).json()
    assert [row["id"] for row in page] == [ids[4], ids[3]]

    client.delete(f"/watchlists/{ids[3]}")
    page = client.get("/watchlists", params={"limit": 2, "before_id": ids[3]}).json()
    assert [row["id"] for row in page] == [ids[2], ids[1]]
