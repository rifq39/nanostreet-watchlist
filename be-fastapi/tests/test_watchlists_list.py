def test_list_watchlists_empty(client):
    response = client.get("/watchlists")
    assert response.status_code == 200
    assert response.json() == []


def test_list_watchlists_returns_created_rows_in_id_order(client):
    first = client.post("/watchlists", json={"name": "Tech"}).json()
    second = client.post("/watchlists", json={"name": "Income"}).json()

    response = client.get("/watchlists")
    assert response.status_code == 200
    body = response.json()
    assert [item["id"] for item in body] == [first["id"], second["id"]]
    assert [item["name"] for item in body] == ["Tech", "Income"]
