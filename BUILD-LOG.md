# Chokhix Build Log

This file tracks what we build, step by step. It is updated at the end of every
working session so progress is easy to pick back up.

Reference: [`PROJECT_PLAN.md`](PROJECT_PLAN.md) (the authoritative plan).
Milestones live in section 14; the implementation sequence in section 15.

---

## Status at a glance

| Milestone | Name | Status |
| --------- | ---- | ------ |
| M0 | Repository foundation | In progress |
| M1 | Auth API | Mostly complete (local) |
| M2 | Request history + persistence | In progress (in-memory done; DB pending) |
| M3 | React dashboard | Not started |
| M4 | Configuration and scenarios | Not started |
| M5 | v0.1 release | Not started |

---

## Session history

### Session 1 — Foundation + local Auth API

**Date:** 2026-12-03

**Goal:** Stand up the monorepo in the BornikLens layout and build a backend
that can be run and tested locally with an API client.

**Done:**

- Created the monorepo structure: `apps/web`, `services/api`, `packages/`
  (`api-contracts`, `clients`), `deploy/` (`compose`, `helm`, `terraform/aws`),
  `docs/` (`architecture`, `decisions`, `development`), `scripts/`, `.github/`.
- Added project standard files: `README.md`, `LICENSE` (Apache-2.0),
  `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `CHANGELOG.md`,
  `.env.example`, `.gitignore`, `.gitattributes`, `.editorconfig`, `Makefile`,
  `docker-compose.yml`.
- Built the FastAPI backend (`services/api`):
  - Config via `pydantic-settings` (`CHOKHIX_*` env vars, `.env` support).
  - `AuthProvider` protocol + normalized `AuthResult` + provider registry.
  - Providers: Basic, Bearer, API key, custom header (constant-time compares,
    normalized error codes, no secret logging).
  - Routes: health, public, auth-test (per scheme), inspect, admin history.
  - Redaction utility applied before recording/logging.
  - In-memory request recorder middleware + bounded store (repository-shaped
    so a DB backend can replace it without touching callers).
  - Pydantic response schemas; `X-Request-ID` on every response.
  - Dockerfile (non-root) and service README.
- Tests: 28 passing (unit: redaction, security; integration: health, all auth
  schemes with valid/invalid/malformed/missing, inspection redaction, history,
  stats). Ruff lint + format clean.
- Verified locally: created a venv (Python 3.12), ran `uvicorn`, and exercised
  every endpoint with `curl` (valid 200s, invalid 401s with normalized errors,
  redacted inspection, recorded history, correct stats).
- Added docs (architecture overview, development guide, ADR-001..004), a CI
  workflow, GitHub issue/PR templates, and example clients (cURL/Python/Node).

**Decisions made:**

- Layout: adopt the BornikLens monorepo conventions (`apps`/`services`/
  `packages`/`deploy`/`docs`) instead of the flat `backend/`+`frontend/` sketch
  in PROJECT_PLAN section 6. The backend service is `services/api`.
- License: **Apache-2.0**.
- Milestone 2's persistence starts as an in-memory store behind a
  repository-shaped interface; SQLite + Alembic replace it next without changing
  the admin API contract.

**Verified environment:** Python 3.12 (via the `py -3.12` launcher), Node 22,
git. Docker is not installed on this machine, so local runs use `uvicorn`
directly; the Compose/Helm/Terraform targets are prepared for later.

**Next up:**

- M2: SQLAlchemy models + Alembic migrations; swap the in-memory store for a
  SQLite-backed repository (keep the admin API contract stable).
- M1 polish: configurable simulated responses (status/delay) and cURL export.
- M3: scaffold the React + TypeScript + Vite dashboard in `apps/web`.
- Protect the admin API (auth + rate limiting) before any non-local exposure.

---

## How to use this log

- Keep entries short and factual: what was built, what was decided, what is next.
- One section per working session.
- Update the "Status at a glance" table when a milestone changes state.
