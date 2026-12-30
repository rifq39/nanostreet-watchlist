# Short note

This project took about **7 hours**, from start to finish on 30 December 2026.

That covers reading the brief, building and testing the backend and the app, both extended requirements, the documentation, and the screen recording. 
I used Grok Build, an AI coding assistant, to help me throughout the project. It wrote most of the code, tests and documentation. I chose the structure and tools, reviewed the results, and asked for changes along the way.

## Architecture

I followed the layers in the brief. The only naming difference is that `backend/` is `be-fastapi/` and `mobile/` is `app-expo/`.

### Backend (`be-fastapi/`)

- `app/routers/` handles HTTP only. It reads the request and passes it to a service.
- `app/services/` holds the watchlist rules, search, daily change and partial-failure handling.
- `app/repositories/` calls Yahoo Finance and CoinGecko, stores watchlists in SQLite, and keeps the short-lived cache.
- `app/models/` defines the request and response models.

### App (`app-expo/`)

- `src/features/watchlist/presentation/` has the screens in `screens/` and the reusable UI in `components/`.
- `src/features/watchlist/business/` has the models and one use case per file, each with its TanStack Query hook.
- `src/features/watchlist/data/` maps backend responses into what the screens show, such as the reason data is missing.
- `src/features/watchlist/service/` calls my backend.
- `src/infrastructure/http/` is the shared HTTP client.
- `src/data/api/generated/` holds the TypeScript types generated from `be-fastapi/openapi.json`.

A request flows from a screen to a use case, then through the service and HTTP client to the backend. The app never calls Yahoo or CoinGecko directly, and only the backend calculates daily change.
