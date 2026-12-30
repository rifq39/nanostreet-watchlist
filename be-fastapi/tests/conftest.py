import json
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app import deps
from app.config import settings
from app.main import app
from app.repositories.sqlite import init_db

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def load_fixture(name: str) -> Any:
    return json.loads((FIXTURES / name).read_text())


@pytest.fixture(autouse=True)
def no_cache(monkeypatch: pytest.MonkeyPatch):
    """Most tests swap upstream data between requests, so caching starts off."""
    for cache in (deps.quote_cache, deps.search_cache):
        cache.clear()
        monkeypatch.setattr(cache, "ttl_seconds", 0)


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    db_path = tmp_path / "nanostreet.db"
    monkeypatch.setattr(settings, "database_path", str(db_path))
    init_db(str(db_path))
    with TestClient(app) as test_client:
        yield test_client
