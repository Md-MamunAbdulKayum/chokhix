# ADR-005: SQLite persistence via SQLAlchemy and Alembic

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

[ADR-004](ADR-004-storage-in-memory-then-sql.md) started request history as an
in-memory store behind a repository interface, with the plan to add a SQL
backend next. For the first release we want durable history (surviving
restarts) that works with zero external services, and a path to PostgreSQL.

## Options considered

- In-memory only: zero setup, but history is lost on restart.
- Embedded SQLite via SQLAlchemy, optional PostgreSQL: durable, no server to
  run for the default case, and portable to a managed database later.
- Require PostgreSQL from the start: durable, but forces every user to run a
  database server just to try the tool.

## Decision

Add a synchronous SQLAlchemy 2.0 store (`SqlRequestStore`) implementing the same
`RequestStore` interface as the in-memory store. The backend is selected by the
`CHOKHIX_DATABASE_URL` setting:

- unset: in-memory (default, zero-config, not durable),
- `sqlite:///./chokhix.db`: embedded SQLite (durable default for real use),
- `postgresql+psycopg://...`: PostgreSQL (optional `postgres` extra).

The schema is owned by Alembic migrations (`services/api/migrations`). The app
applies migrations on startup when a database is configured; the Alembic CLI
works too. DB calls are synchronous and run in a threadpool from async callers,
which is appropriate for a low-volume testing tool.

## Consequences

- Durable history and stats with a one-line setting; still runnable with no
  database at all.
- One schema, verified on SQLite by the test suite; PostgreSQL uses the same
  migrations.
- Synchronous DB access is simple and correct here; if throughput ever matters,
  an async driver can replace it behind the same interface.

## Revisit when

History volume or query patterns need analytics-grade storage, or an async
driver is justified by measured load.
