import pytest

from app.repositories.http import UpstreamError
from app.services.symbols import to_display_symbol, to_yahoo_symbol
from tests.conftest import load_fixture


@pytest.fixture
def berkshire(monkeypatch):
    """Fake Yahoo that, like the real one, only knows BRK-B on the chart endpoint."""
    searches = {
        "BRK.B": load_fixture("yahoo-search-brk.b.json"),
        "BRK-B": load_fixture("yahoo-search-brk-b.json"),
    }
    chart = load_fixture("yahoo-chart-brk-b.json")

    def fake_yahoo(provider, url, params=None):
        if url.endswith("/v1/finance/search"):
            return searches.get(params["q"].upper(), {"quotes": []})
        if url.endswith("/v8/finance/chart/BRK-B"):
            return chart
        raise UpstreamError("yahoo", "yahoo returned HTTP 404", status_code=404)

    monkeypatch.setattr("app.repositories.yahoo.get_json", fake_yahoo)
    monkeypatch.setattr(
        "app.repositories.coingecko.get_json",
        lambda provider, url, params=None: {"coins": []},
    )


@pytest.mark.parametrize("query", ["BRK.B", "brk.b", "BRK-B"])
def test_search_ranks_brk_b_first(client, berkshire, query):
    first = client.get("/search", params={"q": query}).json()["results"][0]
    assert first["id"] == "stock:BRK-B"
    assert first["symbol"] == "BRK.B"


def test_user_can_search_save_and_see_brk_b(client, berkshire):
    watchlist_id = client.post("/watchlists", json={"name": "Value"}).json()["id"]
    found = client.get("/search", params={"q": "BRK.B"}).json()["results"][0]

    saved = client.post(f"/watchlists/{watchlist_id}/items", json={"asset_id": found["id"]})
    assert saved.status_code == 201

    items = client.get(f"/watchlists/{watchlist_id}/items").json()
    assert [(item["symbol"], item["provider_id"]) for item in items] == [("BRK.B", "BRK-B")]


def test_dotted_and_hyphen_forms_are_the_same_asset(client, berkshire):
    watchlist_id = client.post("/watchlists", json={"name": "Value"}).json()["id"]
    url = f"/watchlists/{watchlist_id}/items"

    assert client.post(url, json={"asset_id": "stock:BRK.B"}).status_code == 201
    assert client.post(url, json={"asset_id": "stock:BRK-B"}).status_code == 409


def test_exchange_suffixes_keep_their_dot():
    for symbol in ("AAPL.TO", "VOD.L", "BRK2.L"):
        assert to_yahoo_symbol(symbol) == symbol
        assert to_display_symbol(symbol) == symbol


def test_list_items_returns_404_when_watchlist_missing(client):
    assert client.get("/watchlists/99/items").status_code == 404
