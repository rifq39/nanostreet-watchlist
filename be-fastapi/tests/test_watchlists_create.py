def test_create_watchlist_returns_integer_id(client):
    response = client.post("/watchlists", json={"name": "Tech"})
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["name"] == "Tech"
    assert body["created_at"]
    assert body["updated_at"]
    assert body["created_at"] == body["updated_at"]


def test_create_watchlist_trims_name(client):
    response = client.post("/watchlists", json={"name": "  Income  "})
    assert response.status_code == 201
    assert response.json()["name"] == "Income"


def test_create_watchlist_rejects_blank_name(client):
    response = client.post("/watchlists", json={"name": "   "})
    assert response.status_code == 422


def test_create_watchlist_requires_name(client):
    response = client.post("/watchlists", json={})
    assert response.status_code == 422
