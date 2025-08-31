.PHONY: up down db migrate api web test-api test-web fmt lint

up:
	docker compose up -d

down:
	docker compose down -v

db:
	docker compose exec db psql -U postgres -d outreachpilot

migrate:
	cd apps/api && alembic upgrade head

api:
	cd apps/api && poetry install && uvicorn main:app --host 0.0.0.0 --port 8000 --reload

web:
	cd apps/web && pnpm install && pnpm dev --port 3000

test-api:
	cd apps/api && pytest -q

test-web:
	cd apps/web && pnpm test

fmt:
	cd apps/api && black . && ruff check --fix .
	cd apps/web && pnpm exec prettier -w .

lint:
	cd apps/api && ruff check . && mypy .
	cd apps/web && pnpm lint
