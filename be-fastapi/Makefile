.PHONY: backend test-backend up down

backend:
	docker compose up --build backend

up:
	docker compose up --build

down:
	docker compose down

test-backend:
	docker compose build backend
	docker compose run --rm --no-deps backend pytest -q
