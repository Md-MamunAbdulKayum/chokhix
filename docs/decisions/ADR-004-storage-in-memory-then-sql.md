# ADR-004: In-memory store first, then SQL

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

The project plan calls for SQLite (default) and optional PostgreSQL with Alembic
migrations. But the immediate goal is to run and test locally with a client as
early as possible, with the fewest moving parts.

## Options considered

- Build SQLite + SQLAlchemy + Alembic before anything is runnable — correct
  end state, but delays the first working local demo and adds setup friction.
- Start with a bounded in-memory store behind a repository-shaped interface,
  then swap in a SQL-backed repository without changing the admin API.

## Decision

Start with an in-memory, thread-safe, bounded ring buffer
(`InMemoryRequestStore`) exposing `add`, `list`, `get`, `clear`, and `stats`.
The admin API depends on this interface, not on a concrete database. SQLite +
SQLAlchemy + Alembic replace the implementation in the next milestone without
changing the route contracts.

## Consequences

- The server runs with zero external dependencies today (no DB required).
- History does not survive a restart yet; this is acceptable for the current
  milestone and called out in the docs.
- The admin API contract is stable across the storage swap.

## Revisit when

Persistence across restarts, larger history, or multi-process deployment is
needed — which is exactly the trigger for the SQL milestone.
