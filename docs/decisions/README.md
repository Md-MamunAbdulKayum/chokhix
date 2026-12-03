# Architecture Decision Records (ADRs)

This directory records significant architecture decisions for Chokhix. Each ADR
captures the context, the options considered, the decision, its consequences,
and the conditions that might justify revisiting it.

ADRs are immutable once accepted. To change a decision, add a new ADR that
supersedes the old one and mark the old one as superseded.

## Index

| ADR | Title | Status |
| --- | ----- | ------ |
| [001](ADR-001-monorepo.md) | Monorepo layout | Accepted |
| [002](ADR-002-auth-provider-contract.md) | Modular auth provider contract | Accepted |
| [003](ADR-003-redaction-safe-defaults.md) | Redaction and safe defaults | Accepted |
| [004](ADR-004-storage-in-memory-then-sql.md) | In-memory store first, then SQL | Accepted |
| [005](ADR-005-sqlite-persistence.md) | SQLite persistence via SQLAlchemy and Alembic | Accepted |

## Template

See [ADR-000-template.md](ADR-000-template.md) when writing a new ADR.
