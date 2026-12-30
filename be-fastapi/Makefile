BACKEND_PORT ?= 8000
SQLITE_WEB_PORT ?= 8083
DATABASE_FILE ?= nanostreet.db
DATABASE_PATH ?= /data/nanostreet.db

.PHONY: backend test test-backend up down db db-gui db-migrate db-reset db-shell openapi measure

backend:
	BACKEND_PORT=$(BACKEND_PORT) docker compose up --build backend

up:
	BACKEND_PORT=$(BACKEND_PORT) SQLITE_WEB_PORT=$(SQLITE_WEB_PORT) docker compose up --build

down:
	docker compose down

db: db-gui

db-gui:
	SQLITE_WEB_PORT=$(SQLITE_WEB_PORT) docker compose up -d sqlite-web

db-migrate:
	docker compose exec -T backend python -c "from app.repositories.sqlite import init_db; init_db()"

db-reset:
	docker compose down -v
	BACKEND_PORT=$(BACKEND_PORT) SQLITE_WEB_PORT=$(SQLITE_WEB_PORT) docker compose up -d --build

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
