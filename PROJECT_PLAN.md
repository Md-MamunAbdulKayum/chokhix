# API Authentication Testing Server — Project Plan

> Working repository name: `Chokhix`  
> Tagline: See what your API client sends.
> Status: Draft — MVP planning  
> License recommendation: Apache-2.0 or MIT (choose before first public release)

## 1. Project Summary

An open-source, self-hosted API authentication playground and request inspection server. Developers point their API clients at the server to test authentication behavior, inspect requests, and simulate success and failure responses without building a backend.

### Core value proposition

- Test common HTTP authentication schemes against predictable endpoints.
- See what the client actually sent, with sensitive values redacted.
- Configure valid and invalid credentials and expected response behavior.
- Inspect request history through a React dashboard.
- Run locally with Docker Compose or directly with Python.

### Non-goals for the MVP

- A general-purpose API gateway or reverse proxy.
- Production identity provider.
- Public multi-tenant hosted service.
- Full OAuth/OpenID provider implementation.
- Persisting raw credentials or complete request bodies by default.
- High-volume observability analytics.

## 2. Target Users and Use Cases

### Target users

- Backend and mobile developers testing HTTP clients.
- QA and automation engineers testing authentication cases.
- SDK authors validating auth implementations.
- Developers learning HTTP authentication.

### User stories

1. As a developer, I can send a request using Basic Auth and see whether the credentials were accepted.
2. I can test a Bearer token that is valid, invalid, missing, or expired.
3. I can configure an API key in a custom header or query parameter.
4. I can inspect method, path, headers, query parameters, source IP, User-Agent, status, and duration.
5. I can filter and paginate request history.
6. I can configure simulated responses such as 401, 403, 429, 500, and delayed responses.
7. I can copy a cURL command to reproduce a request.
8. I can run the server locally without creating an external account.

## 3. MVP Scope

### Authentication methods

MVP:
- No authentication
- HTTP Basic
- Bearer token
- API key in a configurable header
- Custom header key/value authentication

After MVP:
- Cookie/session authentication
- JWT validation
- OAuth 2.0 Client Credentials simulation
- HTTP Digest
- HMAC request signing
- mTLS
- AWS Signature Version 4

Authentication providers must be modular. Adding a provider should not require changes to the request logging or database layer.

### API behavior

- Support GET, POST, PUT, PATCH, DELETE, HEAD, and OPTIONS.
- Return predictable JSON.
- Use appropriate status codes and `WWW-Authenticate` headers where applicable.
- Support configurable success and failure response status/body.
- Include a unique request ID in responses and logs.
- Provide an echo/inspection endpoint that reports safe request metadata.
- Allow optional response delay and controlled failure injection in a later MVP increment.

### Dashboard

- Overview metrics.
- Request history table.
- Request detail inspector.
- Filters for time, method, path, status, auth type, and auth result.
- Pagination and sorting.
- Redacted request headers and query parameters.
- Basic auth configuration page.
- API documentation link.

## 4. System Architecture

```text
API client (curl / Java / Python / Node / mobile)
                    |
                    v
             FastAPI application
                    |
          +---------+----------+
          |                    |
          v                    v
   Auth provider chain    Request recorder
          |                    |
          v                    v
   Auth result object      Storage repository
          |                    |
          +---------+----------+
                    |
                    v
       Response policy / JSON response
                    |
                    v
             API client

React + TypeScript dashboard
            |
            v
      Admin REST API
            |
            v
    Service / repository layer
            |
            v
    SQLite (default) / PostgreSQL (optional)
```

### Architectural rules

1. Authentication logic is independent from request persistence.
2. Request recording uses a repository interface.
3. The API and dashboard use explicit Pydantic schemas.
4. The dashboard's administrative API is separate from endpoints under test.
5. Secrets are never included in request-log records.
6. Database migrations are managed with Alembic.
7. Configuration is loaded from environment variables and a local configuration file where appropriate.

## 5. Technology Stack

### Backend

- Python 3.12+
- FastAPI
- Uvicorn
- Pydantic v2
- SQLAlchemy 2.x
- Alembic
- SQLite default
- PostgreSQL optional
- Pytest, pytest-asyncio, HTTPX
- Ruff for linting and formatting
- mypy or Pyright for type checking (choose one for CI)

### Frontend

- React
- TypeScript
- Vite
- Tailwind CSS
- shadcn/ui
- TanStack Query
- TanStack Table
- Recharts
- React Router

### Packaging and delivery

- Docker and Docker Compose
- GitHub Actions
- OpenAPI generated by FastAPI
- One-command local development setup

## 6. Repository Layout

```text
auth-testing-server/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   │   ├── routes/
│   │   │   │   ├── public.py
│   │   │   │   ├── auth_test.py
│   │   │   │   ├── admin_requests.py
│   │   │   │   ├── admin_auth.py
│   │   │   │   └── health.py
│   │   │   └── dependencies.py
│   │   ├── auth/
│   │   │   ├── base.py
│   │   │   ├── registry.py
│   │   │   ├── basic.py
│   │   │   ├── bearer.py
│   │   │   ├── api_key.py
│   │   │   └── custom_header.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   └── redaction.py
│   │   ├── database/
│   │   │   ├── base.py
│   │   │   ├── session.py
│   │   │   └── models/
│   │   ├── schemas/
│   │   ├── repositories/
│   │   ├── services/
│   │   ├── middleware/
│   │   └── logging/
│   ├── migrations/
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   └── security/
│   ├── pyproject.toml
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   ├── components/
│   │   ├── features/
│   │   │   ├── dashboard/
│   │   │   ├── requests/
│   │   │   ├── auth-config/
│   │   │   └── settings/
│   │   ├── services/
│   │   ├── hooks/
│   │   └── types/
│   ├── package.json
│   └── Dockerfile
├── docs/
│   ├── architecture.md
│   ├── authentication.md
│   ├── security.md
│   └── development.md
├── .github/workflows/
├── docker-compose.yml
├── .env.example
├── README.md
├── CONTRIBUTING.md
├── SECURITY.md
├── CODE_OF_CONDUCT.md
└── LICENSE
```

## 7. Authentication Provider Contract

Each provider implements a common interface and returns a normalized result.

```python
from dataclasses import dataclass
from typing import Protocol
from fastapi import Request

@dataclass
class AuthResult:
    auth_type: str
    authenticated: bool
    error_code: str | None = None
    principal: str | None = None
    scopes: list[str] | None = None

class AuthProvider(Protocol):
    async def authenticate(self, request: Request) -> AuthResult:
        ...
```

### Provider requirements

- Never log credential values.
- Use constant-time comparison for secret comparisons where practical.
- Return normalized error codes.
- Keep provider-specific parsing isolated.
- Do not raise unhandled exceptions for ordinary invalid credentials.
- Provide unit tests for missing, malformed, invalid, and valid credentials.

## 8. API Contract

### Endpoints under test

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/v1/public` | No-auth test |
| GET/POST | `/api/v1/auth/basic` | Basic Auth |
| GET/POST | `/api/v1/auth/bearer` | Bearer token |
| GET/POST | `/api/v1/auth/apikey` | API key |
| GET/POST | `/api/v1/auth/custom-header` | Custom header |
| ANY | `/api/v1/inspect` | Safe request inspection |
| GET | `/health/live` | Liveness |
| GET | `/health/ready` | Readiness |

Use an explicit set of methods rather than silently accepting every method. The inspection endpoint should have request-size limits.

### Administrative API

All admin routes must be protected separately from the authentication mechanisms being tested.

| Method | Path | Purpose |
|---|---|---|
| GET | `/admin/api/v1/requests` | List/filter request records |
| GET | `/admin/api/v1/requests/{id}` | Request detail |
| DELETE | `/admin/api/v1/requests` | Clear history |
| GET | `/admin/api/v1/stats` | Dashboard metrics |
| GET/POST | `/admin/api/v1/auth-configs` | List/create auth config |
| GET/PATCH/DELETE | `/admin/api/v1/auth-configs/{id}` | Manage auth config |
| GET | `/admin/api/v1/settings` | Read safe settings |
| PATCH | `/admin/api/v1/settings` | Update settings |

### Example successful response

```json
{
  "success": true,
  "authenticated": true,
  "auth_type": "bearer",
  "request_id": "req_<uuid>",
  "timestamp": "2026-12-03T12:00:00Z"
}
```

### Example failure response

```json
{
  "success": false,
  "authenticated": false,
  "auth_type": "bearer",
  "error": {
    "code": "INVALID_TOKEN",
    "message": "The provided token is invalid"
  },
  "request_id": "req_<uuid>"
}
```

Do not return the expected credential or a token fragment in error messages.

## 9. Database Design

### `request_events`

Append-oriented request history:

- `id` — UUID or integer primary key
- `request_id` — unique request identifier
- `method`
- `path`
- `query_params_redacted` — optional JSON
- `headers_redacted` — optional JSON
- `source_ip`
- `user_agent`
- `auth_type`
- `auth_present`
- `auth_valid`
- `auth_error_code`
- `response_status`
- `duration_ms`
- `request_bytes`
- `response_bytes`
- `created_at`

Do not store raw Authorization, Cookie, Set-Cookie, password, API key, or arbitrary request body by default.

### `auth_configs`

- `id`
- `name`
- `auth_type`
- `enabled`
- `config_json` — non-secret configuration
- `created_at`
- `updated_at`

### `test_credentials`

- `id`
- `auth_config_id`
- `label`
- `username` — optional
- `secret_hash` or encrypted secret, depending on provider needs
- `expires_at`
- `enabled`
- `created_at`

For test tokens that must be compared in plaintext, store only a keyed hash or encrypted value; document the threat model and use a separate encryption key from the database.

### `endpoint_configs`

- `id`
- `path`
- `method`
- `auth_config_id`
- `enabled`
- `success_status`
- `response_template`
- `created_at`
- `updated_at`

### `settings`

- `key`
- `value_json`
- `updated_at`

### Indexes

At minimum:
- `request_events.created_at`
- `request_events.path`
- `request_events.response_status`
- `request_events.auth_type`
- `request_events.auth_valid`

Use composite indexes based on actual filter patterns after profiling.

## 10. Request Capture and Redaction

Capture:
- Request ID
- Method and path
- Timestamp
- Source IP
- User-Agent
- Content type
- Content length
- Selected headers and query parameters after redaction
- Authentication type and result
- Response status and duration

Redact by default:
- `Authorization`
- `Proxy-Authorization`
- `Cookie`
- `Set-Cookie`
- headers matching `*token*`, `*secret*`, `*password*`, `*key*`
- query parameters with sensitive names

Important: redact values before the database write and before any structured application log output. Provide user-configurable additional redaction patterns, but never allow users to disable redaction of core credential fields in the default safe mode.

## 11. Security Model

### Safe defaults

- Bind to `127.0.0.1` by default.
- Admin UI/API requires a local admin password or configured access token when exposed beyond localhost.
- Generate a random admin secret on first run, display it once, and document rotation.
- Never ship default production credentials.
- Restrict CORS to the dashboard origin.
- Apply request body size limits.
- Apply rate limits to admin routes and test endpoints.
- Use secure secret handling and redact logs.
- Trust `X-Forwarded-For` only when the immediate proxy is explicitly trusted.
- Avoid arbitrary outbound HTTP requests and proxy features in the MVP.
- Use CSRF protection if admin auth uses cookies.
- Provide data deletion and retention controls.

### Threats to consider

- Accidental exposure of tokens in request history.
- Publicly exposed admin dashboard.
- Credential brute force.
- Oversized request bodies.
- Malicious configuration values.
- Spoofed forwarded IP headers.
- Stored XSS through captured header/body values.
- Database file permissions and secret-key leakage.

## 12. Frontend UX

### Navigation

- Overview
- Requests
- Authentication
- Endpoint scenarios
- Settings
- Documentation

### Request explorer

Columns:
- Time
- Method
- Path
- Auth type
- Auth result
- Status
- Duration

Details view tabs:
- Overview
- Request
- Response
- Authentication

All captured values must be rendered as text, never trusted HTML.

### Overview cards

- Total requests
- Successful auth
- Failed auth
- Auth success percentage
- Requests per minute
- Median / p95 latency (if enough data)

Charts:
- Requests over time
- Auth results by type
- Status code distribution

## 13. Testing Strategy

### Unit tests

- Provider credential parsing and validation.
- Redaction rules.
- Configuration validation.
- Response policy.
- Repository filtering and pagination.

### Integration tests

- Send requests to each auth endpoint using HTTPX.
- Verify correct status codes and response schema.
- Verify request events are recorded.
- Verify admin routes are protected.
- Verify migrations work on SQLite and PostgreSQL.

### Security tests

- Ensure raw secrets never appear in stored request records.
- Ensure secrets never appear in application logs.
- Test malformed Authorization headers.
- Test oversized payload rejection.
- Test spoofed forwarding headers.
- Test XSS-like strings in headers and query values.
- Test rate limits and admin authorization.

### CI

GitHub Actions should run:
1. Ruff format/check
2. Type check
3. Pytest
4. Frontend lint and type check
5. Frontend build
6. Docker build

## 14. Milestones and Acceptance Criteria

### M0 — Repository foundation

- Repository, license, README skeleton.
- Backend and frontend project scaffolding.
- Docker Compose for local development.
- CI workflow.

Acceptance: clean clone starts successfully and CI passes.

### M1 — Auth API

- Public, Basic, Bearer, API Key, custom-header endpoints.
- Normalized auth result.
- Consistent JSON responses.
- OpenAPI docs.

Acceptance: valid, missing, malformed, and invalid credentials are covered by tests.

### M2 — Request history

- SQLAlchemy models and Alembic.
- SQLite persistence.
- Request recorder and redaction.
- Admin list/detail/filter API.

Acceptance: request metadata appears in history; secrets are not persisted.

### M3 — React dashboard

- Overview.
- Request explorer.
- Request details.
- Filtering and pagination.

Acceptance: user can inspect requests without querying the database manually.

### M4 — Configuration and scenarios

- Auth config CRUD.
- Test credential management.
- Simulated status codes and delays.
- Request replay/cURL export.

Acceptance: user can configure and reproduce common success/failure cases from the UI.

### M5 — v0.1 release

- Docker Compose production-like setup.
- Documentation and screenshots.
- Security guide.
- Example client snippets.
- Tagged release.

Acceptance: new user can install, configure, send a test request, and inspect it by following the README.

## 15. Cursor-Ready Implementation Sequence

Work in small, testable tasks. Do not ask the coding agent to implement the entire application in one prompt.

1. Create monorepo structure and backend FastAPI health endpoint.
2. Add settings management with Pydantic and `.env.example`.
3. Add SQLAlchemy session and Alembic migration setup.
4. Implement `AuthProvider` protocol and normalized `AuthResult`.
5. Implement Basic Auth provider with tests.
6. Implement Bearer provider with tests.
7. Implement API Key and custom-header providers.
8. Implement auth test routes and response schemas.
9. Add request recorder middleware/service and redaction.
10. Add request event model and persistence tests.
11. Add admin request list/detail/filter APIs.
12. Add admin authentication and security tests.
13. Scaffold React + TypeScript + Vite.
14. Add dashboard layout and API client.
15. Implement request explorer and detail inspector.
16. Implement overview metrics and charts.
17. Add auth configuration UI.
18. Add Docker Compose and container health checks.
19. Add CI, docs, security policy, and release workflow.

For every task, ask the coding agent to:
- Inspect existing files before editing.
- Implement only the named task.
- Add or update tests.
- Run relevant tests and report results.
- Avoid unrelated refactoring.
- Never include secrets in fixtures or logs.

## 16. Open Source Release Checklist

- [ ] Choose final project name and check GitHub/package/domain availability.
- [ ] Choose MIT or Apache-2.0 license.
- [ ] Add README with quick start and screenshots.
- [ ] Add architecture and authentication docs.
- [ ] Add `CONTRIBUTING.md`.
- [ ] Add `CODE_OF_CONDUCT.md`.
- [ ] Add `SECURITY.md` with vulnerability reporting instructions.
- [ ] Add issue and pull request templates.
- [ ] Add GitHub Actions CI.
- [ ] Add Docker Compose quick start.
- [ ] Add example cURL, Python, Java, and Node clients.
- [ ] Add data retention and redaction documentation.
- [ ] Confirm no secrets are committed.
- [ ] Tag `v0.1.0`.

## 17. README Tagline

**Test your API client's authentication. Inspect every request. Simulate every failure.**

Short description:

An open-source, self-hosted API authentication playground with configurable auth endpoints, safe request logging, and a React request inspector.
