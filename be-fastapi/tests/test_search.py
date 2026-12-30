from app.repositories.coingecko import CoinGeckoClient
from app.repositories.yahoo import YahooClient
from app.services.search_service import SearchService
from app.utils import to_display_symbol, yahoo_query_variants
from tests.conftest import load_fixture


def search_service() -> SearchService:
    return SearchService(YahooClient(), CoinGeckoClient())


def test_class_share_display_symbol_uses_dot():
    assert to_display_symbol("BRK-B") == "BRK.B"
    assert to_display_symbol("AAPL") == "AAPL"


def test_brk_dot_search_also_queries_hyphen_form():
    assert "BRK-B" in [item.upper() for item in yahoo_query_variants("BRK.B")]


def test_search_apple_keeps_equities_and_drops_futures(monkeypatch):
    apple = load_fixture("yahoo-search-apple.json")

    monkeypatch.setattr(
        "app.repositories.yahoo.get_json",
        lambda provider, url, params=None: apple,
    )
    monkeypatch.setattr(
        "app.repositories.coingecko.get_json",
        lambda provider, url, params=None: {"coins": []},
    )

    response = search_service().search("apple")
    symbols = [item.symbol for item in response.results]
    assert "AAPL" in symbols
    assert "SAAPL=F" not in symbols
    assert all(item.type.value == "stock" for item in response.results)
    assert response.provider_errors == []


def test_search_brk_dot_b_returns_class_b_share(monkeypatch):
    dotted = load_fixture("yahoo-search-brk.b.json")
    hyphen = load_fixture("yahoo-search-brk-b.json")
    calls = []

    def fake_get_json(provider, url, params=None):
        calls.append(params["q"])
        if params["q"] == "BRK.B":
            return dotted
        if params["q"] == "BRK-B":
            return hyphen
        return {"quotes": []}

    monkeypatch.setattr("app.repositories.yahoo.get_json", fake_get_json)
    monkeypatch.setattr(
        "app.repositories.coingecko.get_json",
        lambda provider, url, params=None: {"coins": []},
    )

    response = search_service().search("BRK.B")
    berkshire = next(item for item in response.results if item.provider_id == "BRK-B")
    assert berkshire.symbol == "BRK.B"
    assert berkshire.type.value == "stock"
    assert berkshire.id == "stock:BRK-B"
    assert "BRK-B" in calls


def test_search_reports_yahoo_failure(monkeypatch):
    from app.repositories.http import UpstreamError

    def fail_yahoo(provider, url, params=None):
        raise UpstreamError("yahoo", "yahoo returned HTTP 429", status_code=429)

    monkeypatch.setattr("app.repositories.yahoo.get_json", fail_yahoo)
    monkeypatch.setattr(
        "app.repositories.coingecko.get_json",
        lambda provider, url, params=None: {"coins": []},
    )

    response = search_service().search("apple")
    assert response.results == []
    assert response.provider_errors[0].provider == "yahoo"


def test_search_endpoint(client, monkeypatch):
    monkeypatch.setattr(
        "app.repositories.yahoo.get_json",
        lambda provider, url, params=None: load_fixture("yahoo-search-apple.json"),
    )
    monkeypatch.setattr(
        "app.repositories.coingecko.get_json",
        lambda provider, url, params=None: {"coins": []},
    )
    response = client.get("/search", params={"q": "apple"})
    assert response.status_code == 200
    body = response.json()
    assert body["query"] == "apple"
    assert body["results"][0]["symbol"] == "AAPL"
    assert body["results"][0]["type"] == "stock"


def test_search_requires_query(client):
    response = client.get("/search")
    assert response.status_code == 422


def test_empty_yahoo_search_is_retried_once(monkeypatch):
    answers = [load_fixture("yahoo-search-empty.json"), load_fixture("yahoo-search-apple.json")]
    calls = []

    def fake_get_json(provider, url, params=None):
        calls.append(params)
        return answers[len(calls) - 1]

    monkeypatch.setattr("app.repositories.yahoo.get_json", fake_get_json)

    assets = YahooClient().search("apple")
    assert assets[0].symbol == "AAPL"
    assert len(calls) == 2
    assert calls[1]["q"] == "apple"
    assert calls[1] != calls[0]


def test_search_with_no_matches_stops_after_one_retry(monkeypatch):
    calls = []

    def fake_get_json(provider, url, params=None):
        calls.append(params)
        return load_fixture("yahoo-search-empty.json")

    monkeypatch.setattr("app.repositories.yahoo.get_json", fake_get_json)
    monkeypatch.setattr(
        "app.repositories.coingecko.get_json",
        lambda provider, url, params=None: {"coins": []},
    )

    response = search_service().search("zzzz")
    assert response.results == []
    assert response.provider_errors == []
    assert len(calls) == 2


def test_failed_yahoo_retry_is_reported(monkeypatch):
    from app.repositories.http import UpstreamError

    def fake_get_json(provider, url, params=None):
        if "listsCount" in params:
            raise UpstreamError("yahoo", "yahoo returned HTTP 503", status_code=503)
        return load_fixture("yahoo-search-empty.json")

    monkeypatch.setattr("app.repositories.yahoo.get_json", fake_get_json)
    monkeypatch.setattr(
        "app.repositories.coingecko.get_json",
        lambda provider, url, params=None: {"coins": []},
    )

    response = search_service().search("apple")
    assert response.provider_errors[0].provider == "yahoo"
