import json
from pathlib import Path

from app.main import app

OPENAPI_FILE = Path(__file__).resolve().parents[1] / "openapi.json"


def test_exported_openapi_matches_the_api():
    exported = json.loads(OPENAPI_FILE.read_text())
    assert exported == json.loads(json.dumps(app.openapi())), "Run `make openapi` to update openapi.json"
