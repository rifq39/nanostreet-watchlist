"""Print the OpenAPI schema. Run `make openapi` to save it to openapi.json."""

import json

from app.main import app

if __name__ == "__main__":
    print(json.dumps(app.openapi(), indent=2))
