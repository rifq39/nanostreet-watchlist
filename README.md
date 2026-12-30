# NanoStreet watchlist

A watchlist app for stocks and crypto. The FastAPI backend reads market data from Yahoo Finance and CoinGecko and stores watchlists in SQLite. The Expo app talks only to this backend.

| Folder | Project |
| --- | --- |
| `be-fastapi/` | Python and FastAPI backend |
| `app-expo/` | Expo, React Native and TypeScript app |

## Prerequisites

- Docker with Docker Compose
- Node.js 22.13+, 24.3+ or 26+, with npm
- `make`

No API keys are needed. Each command below starts from the repository root.

## Run the backend

```sh
cp be-fastapi/.env.example be-fastapi/.env
make -C be-fastapi backend
```

The first command creates your local settings. The second builds the image and runs the API on http://localhost:8000. The database is created on startup. Interactive API docs are at http://localhost:8000/docs.

## Run the app

Keep the backend running and open a second terminal.

```sh
cp app-expo/.env.example app-expo/.env
make -C app-expo install
make -C app-expo web
```

`make web` opens the app in a browser. You can also use `make -C app-expo ios`, `make -C app-expo android`, or `make -C app-expo start` for Expo Go.

The app calls http://localhost:8000 by default. For the Android emulator or a real phone, change `EXPO_PUBLIC_API_URL` in `app-expo/.env` before starting the app. Use `http://10.0.2.2:8000` for the Android emulator or `http://<your-computer-ip>:8000` for a real phone.

## Run the tests

```sh
make -C be-fastapi test
make -C app-expo install
make -C app-expo test
make -C app-expo typecheck
```

Tests use saved fixtures and mocks, so they never call Yahoo or CoinGecko. Notes on the captured responses are in [be-fastapi/fixtures/README.md](be-fastapi/fixtures/README.md).

To measure upstream load, run `make -C be-fastapi measure`. It opens a watchlist of 20 stocks and 10 coins twice against the real providers and prints the request counts.

## Regenerate the mobile types

```sh
make -C app-expo install
make -C app-expo generate-api
```

This exports the schema to `be-fastapi/openapi.json` and regenerates the TypeScript types in `app-expo/src/data/api/generated/`. A backend test fails if `openapi.json` is out of date.

## Configuration

Change these in `be-fastapi/.env` and restart the backend. You can also pass one in front of the backend command, which overrides the file, for example `BACKEND_PORT=8001 make -C be-fastapi backend`.

| Variable | Default |
| --- | --- |
| `YAHOO_BASE_URL` | `https://query1.finance.yahoo.com` |
| `COINGECKO_BASE_URL` | `https://api.coingecko.com/api/v3` |
| `BACKEND_PORT` | `8000` |
| `HTTP_TIMEOUT_SECONDS` | `10` |
| `CACHE_TTL_SECONDS` | `60` (0 turns the cache off) |

If you change `BACKEND_PORT`, set `EXPO_PUBLIC_API_URL` in `app-expo/.env` to match.

To see how the app handles a provider outage, point one provider at an address that doesn't answer:

```sh
COINGECKO_BASE_URL=http://127.0.0.1:9 make -C be-fastapi backend
```

## API

| Endpoint | Purpose |
| --- | --- |
| `GET /search?q=` | Search stocks and crypto |
| `GET /watchlists` | List watchlists, newest first |
| `POST /watchlists` | Create a watchlist |
| `GET /watchlists/{id}` | Watchlist with prices and daily change |
| `PATCH /watchlists/{id}` | Rename a watchlist |
| `DELETE /watchlists/{id}` | Delete a watchlist |
| `GET /watchlists/{id}/items` | Saved items without prices |
| `POST /watchlists/{id}/items` | Add an asset |
| `DELETE /watchlists/{id}/items/{asset_id}` | Remove an asset |
| `PUT /watchlists/{id}/items/order` | Save a new order |

An asset id looks like `stock:BRK-B` or `crypto:ethereum`.

List endpoints return everything unless you pass `limit` (1 to 100). `GET /watchlists` pages with `before_id`. The others page with `offset`. `GET /watchlists/{id}?sort=daily_change` ranks items without changing the saved order.

## Other backend commands

- `make -C be-fastapi up` runs the backend and a database viewer on http://localhost:8083.
- `make -C be-fastapi down` stops the containers.
- `make -C be-fastapi db-reset` deletes all saved watchlists and starts again.

See [DECISIONS.md](DECISIONS.md) for the design choices.
