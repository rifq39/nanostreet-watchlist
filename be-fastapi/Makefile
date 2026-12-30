# Ports come from .env or the environment. Docker Compose has the defaults.
DATABASE_PATH ?= /data/nanostreet.db

.PHONY: backend test test-backend up down db db-gui db-migrate db-reset db-shell openapi measure

backend:
	docker compose up --build backend

up:
	docker compose up --build

down:
	docker compose down

db: db-gui

db-gui:
	docker compose up -d sqlite-web

db-migrate:
	docker compose exec -T backend python -c "from app.repositories.sqlite import init_db; init_db()"

db-reset:
	docker compose down -v
	docker compose up -d --build

db-shell:
	docker compose exec -T backend python -c 'import sqlite3; con = sqlite3.connect("$(DATABASE_PATH)"); print("\n\n".join(row[0] for row in con.execute("SELECT sql FROM sqlite_master WHERE sql IS NOT NULL ORDER BY name")))'

test:
	docker compose build backend
	docker compose run --rm --no-deps backend pytest -q

test-backend: test

openapi:
	docker compose build backend
	docker compose run --rm --no-deps -T backend python -m app.export_openapi > openapi.json.tmp
	mv openapi.json.tmp openapi.json

# Calls the real providers and counts requests for two opens of a 30-item watchlist.
measure:
	docker compose build backend
	docker compose run --rm --no-deps -T backend python -m app.measure_upstream
