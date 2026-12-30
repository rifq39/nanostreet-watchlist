from tests.test_watchlists_detail import HOUR_MS, NOW_MS, _serve, watchlist_url  # noqa: F401
from tests.test_watchlists_items_add import _mock_known_assets, _watchlist


def _ids(items):
    return [item["asset_id"] for item in items]


def test_search_pages_through_mixed_results(client, monkeypatch):
    quotes = [{"symbol": f"S{n}", "quoteType": "EQUITY", "shortname": f"Stock {n}"} for n in range(3)]
    coins = [{"id": f"c{n}", "symbol": f"c{n}", "name": f"Coin {n}"} for n in range(2)]
    _serve(monkeypatch, yahoo={"quotes": quotes}, coingecko={"coins": coins})

    first = client.get("/search", params={"q": "x", "limit": 3}).json()
    assert [r["id"] for r in first["results"]] == ["stock:S0", "crypto:c0", "stock:S1"]
    assert (first["total"], first["next_offset"]) == (5, 3)

    last = client.get("/search", params={"q": "x", "limit": 3, "offset": 3}).json()
    assert [r["id"] for r in last["results"]] == ["crypto:c1", "stock:S2"]
    assert last["next_offset"] is None


def test_list_items_pages_in_saved_order(client, monkeypatch):
    _mock_known_assets(monkeypatch)
    url = f"/watchlists/{_watchlist(client)}/items"
    for asset_id in ("stock:AAPL", "crypto:ethereum", "stock:BRK-B"):
        client.post(url, json={"asset_id": asset_id})

    assert _ids(client.get(url, params={"limit": 2}).json()) == ["stock:AAPL", "crypto:ethereum"]
    assert _ids(client.get(url, params={"limit": 2, "offset": 2}).json()) == ["stock:BRK-B"]
    assert client.get(url, params={"limit": 0}).status_code == 422


def test_detail_page_only_fetches_its_own_prices(client, watchlist_url, monkeypatch):  # noqa: F811
    calls = []
    monkeypatch.setattr("app.repositories.coingecko.get_json", lambda *a, **k: calls.append(a) or {"prices": []})

    second = client.get(watchlist_url, params={"limit": 1, "offset": 1}).json()
    assert _ids(second["items"]) == ["stock:AAPL"]
    assert (second["total"], second["next_offset"]) == (2, None)
    assert calls == []

    assert client.get(watchlist_url, params={"limit": 1}).json()["next_offset"] == 1


def test_detail_sorts_across_pages_and_keeps_saved_order(client, watchlist_url, monkeypatch):  # noqa: F811
    # AAPL is second in the saved order with about -0.1%.
    _serve(monkeypatch, coingecko={"prices": [[NOW_MS - 24 * HOUR_MS, 100], [NOW_MS, 90]]})
    top = client.get(watchlist_url, params={"limit": 1, "sort": "daily_change"}).json()
    assert _ids(top["items"]) == ["stock:AAPL"]
    assert top["next_offset"] == 1

    _serve(monkeypatch, coingecko={"prices": []})
    ranked = client.get(watchlist_url, params={"sort": "daily_change"}).json()
    assert _ids(ranked["items"]) == ["stock:AAPL", "crypto:ethereum"]

    assert _ids(client.get(watchlist_url).json()["items"]) == ["crypto:ethereum", "stock:AAPL"]
