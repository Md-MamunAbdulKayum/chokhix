# Chokhix API

The FastAPI backend for Chokhix. It exposes authentication-test endpoints, a
safe request-inspection endpoint, and an administrative request-history API.

## Run locally

From this directory (`services/api`):

```bash
# create and activate a virtual environment (Python 3.12+)
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -e ".[dev]"

# start the server (defaults to 127.0.0.1:8080)
uvicorn app.main:app --reload
```

Interactive API docs are then available at <http://127.0.0.1:8080/docs>.

## Default local test credentials

These exist only to let you try the endpoints immediately. Override them with
`CHOKHIX_*` environment variables (or a `.env` file) before exposing the server.

| Scheme | How to send | Default value |
| ------ | ----------- | ------------- |
| Basic | `Authorization: Basic base64(user:pass)` | `demo` / `demo-password` |
| Bearer | `Authorization: Bearer <token>` | `demo-bearer-token` |
| API key | `X-API-Key: <key>` | `demo-api-key` |
| Custom header | `X-Chokhix-Auth: <value>` | `demo-custom-value` |

## Endpoints

| Method | Path | Purpose |
| ------ | ---- | ------- |
| GET | `/health/live` | Liveness |
| GET | `/health/ready` | Readiness |
| GET/POST | `/api/v1/public` | No-auth test |
| GET/POST | `/api/v1/auth/basic` | Basic auth |
| GET/POST | `/api/v1/auth/bearer` | Bearer token |
| GET/POST | `/api/v1/auth/apikey` | API key |
| GET/POST | `/api/v1/auth/custom-header` | Custom header |
| ANY | `/api/v1/inspect` | Safe request inspection |
| GET | `/admin/api/v1/requests` | List recorded requests (filters, sort, paginate) |
| GET | `/admin/api/v1/requests/{id}` | Request detail |
| DELETE | `/admin/api/v1/requests` | Clear history |
| GET | `/admin/api/v1/stats` | Aggregate metrics |
| GET | `/admin/api/v1/settings` | Non-secret runtime settings |

### Request history filters

`GET /admin/api/v1/requests` accepts: `method`, `path` (substring),
`response_status`, `auth_type`, `auth_valid`, `since`, `until` (ISO 8601),
`sort` (`created_at`, `duration_ms`, `response_status`, `method`, `path`),
`order` (`asc`/`desc`), `limit` (1-500), and `offset`.

## Storage

By default, request history is kept **in memory** (zero-config, not durable).
To persist it, set a database URL:

```bash
# SQLite (embedded, no server needed)
export CHOKHIX_DATABASE_URL=sqlite:///./chokhix.db   # PowerShell: $env:CHOKHIX_DATABASE_URL='sqlite:///./chokhix.db'
uvicorn app.main:app --reload
```

The app applies Alembic migrations on startup. To run them manually (or for
PostgreSQL):

```bash
CHOKHIX_DATABASE_URL=sqlite:///./chokhix.db alembic upgrade head
```

PostgreSQL is supported via the optional extra:

```bash
pip install -e ".[dev,postgres]"
export CHOKHIX_DATABASE_URL=postgresql+psycopg://chokhix:chokhix@localhost:5432/chokhix
```

## Tests

```bash
pytest -q        # includes a SQLite-backed suite that runs real migrations
ruff check .
```

## Notes

- Admin routes are **not yet protected**; admin auth and rate limiting come in a
  later milestone.
- Secrets are redacted before anything is recorded or logged, including in the
  database.
