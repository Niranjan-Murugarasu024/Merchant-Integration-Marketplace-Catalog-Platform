# Merchant Integration & Marketplace Catalog Platform

A Python backend portfolio project that demonstrates merchant API integrations, canonical catalog normalization, PostgreSQL data modeling, idempotent synchronization, validation, and integration troubleshooting.

> This is an independently developed marketplace reference implementation inspired by public delivery-marketplace integration challenges. It is not Uber's internal architecture or a reverse-engineered Uber system.

## Features

- Three mock merchant APIs with deliberately different response structures: restaurant, supermarket and convenience store.
- Provider-specific Python connectors with pagination, timeouts, bounded retries and HTTP error handling.
- Canonical Pydantic product model and provider-specific normalization.
- PostgreSQL schema for merchants, stores, catalogs, categories, products, variants, store listings, price history, inventory, restaurant menu modifiers, external ID mappings, sync runs, raw payloads and errors.
- Idempotent product/listing synchronization and per-record failure isolation.
- FastAPI endpoints for merchants, stores, integrations, catalog, inventory and sync history.
- Airflow DAG to trigger integration syncs on a schedule.
- Docker Compose local environment and Pytest unit, integration and contract tests.

## Architecture

See [docs/architecture.md](docs/architecture.md), [docs/database_schema.md](docs/database_schema.md), [docs/api_documentation.md](docs/api_documentation.md) and [docs/runbook.md](docs/runbook.md).

## Quick start with Docker

Prerequisite: Docker Desktop or Docker Engine with the Compose plugin.

```bash
git clone <your-repository-url>
cd merchant-integration-platform
docker compose up --build -d
```

The Compose stack starts PostgreSQL, the main FastAPI app and three mock merchant APIs. The application runs the initial Alembic bootstrap migration before starting.

Check health:

```bash
curl http://localhost:8000/health
curl http://localhost:8001/health
curl http://localhost:8002/health
curl http://localhost:8003/health
```

Open interactive API documentation at <http://localhost:8000/docs>.

### Seed demo data

```bash
docker compose exec merchant-app python scripts/seed_demo.py
```

This creates three merchants, stores and integration connections pointing to the mock merchant services on the internal Docker network.

### Trigger a synchronization

List integration connections:

```bash
curl http://localhost:8000/api/v1/integrations
```

Copy one connection UUID and run:

```bash
curl -X POST http://localhost:8000/api/v1/integrations/<CONNECTION_UUID>/sync
```

Inspect the run returned by the API. Then retrieve catalog and inventory using the associated store UUID:

```bash
curl http://localhost:8000/api/v1/stores/<STORE_UUID>/catalog
curl http://localhost:8000/api/v1/stores/<STORE_UUID>/inventory
```

Useful endpoints:

- `GET /api/v1/integrations/{connection_id}/errors`
- `GET /api/v1/sync-runs`
- `GET /api/v1/sync-runs/{run_id}`
- `GET /api/v1/stores/{store_id}/catalog?category=Pizza&available=true`

## Run locally without Docker

Create a virtual environment and install dependencies:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Set `DATABASE_URL` in `.env` to a running PostgreSQL instance. For a quick local-only experiment, SQLite can be used with `DATABASE_URL=sqlite:///./catalog.db` and `AUTO_CREATE_TABLES=true`; PostgreSQL is the intended database for the project.

Start the app:

```bash
uvicorn app.main:app --reload
```

Start each mock API in a separate terminal:

```bash
uvicorn mock_merchants.restaurant_api.main:app --port 8001 --reload
uvicorn mock_merchants.supermarket_api.main:app --port 8002 --reload
uvicorn mock_merchants.convenience_api.main:app --port 8003 --reload
```

Register integrations using `http://localhost:8001`, `http://localhost:8002` and `http://localhost:8003` as their respective base URLs.

## Run tests

```bash
pytest -q
```

The tests use an isolated in-memory SQLite database for portability. The application itself is designed for PostgreSQL and should be exercised against PostgreSQL before publishing performance or reliability claims.

## Airflow scheduling

The DAG is in `airflow/dags/merchant_catalog_sync.py`. Copy it into your Airflow DAG folder and install `requests` in the Airflow environment. Configure:

- Airflow Variable `MERCHANT_INTEGRATION_IDS`: comma-separated integration connection UUIDs.
- Environment variable `MERCHANT_PLATFORM_API_URL`: application base URL reachable by the Airflow worker (for example `http://merchant-app:8000`).

The DAG triggers the application's sync endpoint. It does not duplicate connector or catalog business logic inside Airflow.

## Important implementation notes

- Do not put real API secrets in source control. `secret_ref` is only a placeholder reference; a real deployment should integrate a secrets manager and implement provider-specific authentication.
- The demo uses deterministic mock data. No real merchant endpoints are called.
- Synchronization is synchronous in the API request for clarity. A production system should enqueue jobs and implement distributed locking to prevent overlapping runs for the same connection.
- The initial migration bootstraps metadata for this portfolio MVP. Generate explicit Alembic migrations for subsequent schema changes.
- Raw payload retention, privacy, encryption, alert delivery and operational SLAs need explicit production policies.

## Suggested engineering extensions

1. Add provider token refresh and per-merchant rate-limit configuration.
2. Add cursor-based incremental synchronization and deletion/tombstone handling.
3. Add asynchronous job execution and distributed integration locks.
4. Add category taxonomy mapping and product deduplication across merchants.
5. Add CSV/XML feed connectors and contract tests for schema drift.
6. Add metrics, alert delivery, and a dashboard for integration health.

## License

Add a license file before distributing the repository publicly. Use only synthetic data in this project.
