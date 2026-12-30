def test_delete_watchlist_removes_the_row(client):
    created = client.post("/watchlists", json={"name": "Tech"}).json()
    other = client.post("/watchlists", json={"name": "Income"}).json()

    response = client.delete(f"/watchlists/{created['id']}")
    assert response.status_code == 204
    assert response.content == b""

    listed = client.get("/watchlists").json()
    assert [item["id"] for item in listed] == [other["id"]]
    assert [item["name"] for item in listed] == ["Income"]


def test_delete_watchlist_returns_404_when_missing(client):
    response = client.delete("/watchlists/99")
    assert response.status_code == 404
    assert response.json()["detail"] == "Watchlist not found"
