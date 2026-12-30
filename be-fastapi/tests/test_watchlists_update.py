def test_update_watchlist_renames_and_keeps_created_at(client):
    created = client.post("/watchlists", json={"name": "Tech"}).json()

    response = client.patch(f"/watchlists/{created['id']}", json={"name": "  Growth  "})
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == created["id"]
    assert body["name"] == "Growth"
    assert body["created_at"] == created["created_at"]
    assert body["updated_at"] != created["updated_at"]

    listed = client.get("/watchlists").json()
    assert listed[0]["name"] == "Growth"


def test_update_watchlist_rejects_blank_name(client):
    created = client.post("/watchlists", json={"name": "Tech"}).json()
    response = client.patch(f"/watchlists/{created['id']}", json={"name": "   "})
    assert response.status_code == 422


def test_update_watchlist_returns_404_when_missing(client):
    response = client.patch("/watchlists/99", json={"name": "Growth"})
    assert response.status_code == 404
    assert response.json()["detail"] == "Watchlist not found"
