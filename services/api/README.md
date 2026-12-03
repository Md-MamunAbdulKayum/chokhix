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
| GET | `/admin/api/v1/requests` | List recorded requests |
| GET | `/admin/api/v1/requests/{id}` | Request detail |
| DELETE | `/admin/api/v1/requests` | Clear history |
| GET | `/admin/api/v1/stats` | Aggregate metrics |

## Tests

```bash
pytest -q
ruff check .
```

## Notes

- Request history is kept **in memory** in this milestone. SQLite/PostgreSQL
  persistence (with Alembic migrations) is added later.
- Admin routes are **not yet protected**; admin auth and rate limiting come in a
  later milestone.
- Secrets are redacted before anything is recorded or logged.
