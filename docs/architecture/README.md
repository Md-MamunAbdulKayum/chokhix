# Architecture overview

A short map of the system. The authoritative plan lives in
[`PROJECT_PLAN.md`](../../PROJECT_PLAN.md); decisions are recorded as
[ADRs](../decisions/).

## The idea in one paragraph

Chokhix is a request target for API clients. A client sends an HTTP request with
some authentication scheme; Chokhix evaluates it with a modular auth provider,
returns a normalized JSON result, records redacted request metadata, and lets
you inspect exactly what was sent. There is no business logic behind the
endpoints: the point is to exercise and observe authentication.

## Components

| Component | Tech | Owns |
| --------- | ---- | ---- |
| `services/api` | Python / FastAPI | Auth-test endpoints, inspection, redaction, admin history API |
| `apps/web` | React + TypeScript | Dashboard (added over the roadmap) |
| `packages/api-contracts` | OpenAPI | Shared API contract |
| `packages/clients` | cURL/Python/Node | Example clients |

## Request flow

```text
API client (curl / Python / Node / mobile)
        |
        v
  RequestRecorderMiddleware  -- generates request_id, times the request
        |
        v
  Route  --->  AuthProvider (basic | bearer | apikey | custom-header)
        |            |
        |            v
        |        AuthResult (normalized: authenticated, error_code, ...)
        v
  Normalized JSON response (+ WWW-Authenticate on 401)
        |
        v
  Redaction  --->  Request store (in-memory now; SQLite/PostgreSQL later)
        |
        v
  Admin history / stats API  --->  dashboard
```

## Key principles

- Authentication logic is independent from request persistence.
- Providers are modular; adding one touches only the registry.
- Secrets are redacted before any write or log, and core credential fields can
  never be un-redacted in the default safe mode.
- The request store is accessed through a repository-shaped interface so the
  backend can move from in-memory to SQL without changing callers.

## Guiding ADRs

- [ADR-001](../decisions/ADR-001-monorepo.md) Monorepo in the BornikLens layout
- [ADR-002](../decisions/ADR-002-auth-provider-contract.md) Modular auth provider contract
- [ADR-003](../decisions/ADR-003-redaction-safe-defaults.md) Redaction and safe defaults
- [ADR-004](../decisions/ADR-004-storage-in-memory-then-sql.md) In-memory store first, then SQL
