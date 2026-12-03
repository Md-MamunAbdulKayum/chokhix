# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Web dashboard (`apps/web`): React + TypeScript + Vite single-page app with
  four views built on the admin API: Overview (metrics and a status-code
  chart), Requests (filter, sort, paginate, and inspect a single event),
  Playground (fire a request at any auth endpoint and read the response), and
  Settings (read-only runtime configuration).
- Dev server proxy for `/api`, `/admin`, and `/health` so the dashboard shares
  one origin with the API, plus a production `Dockerfile` (nginx) and a `web`
  service wired into `docker-compose.yml`.

- Optional persistent storage for request history: SQLite by default (embedded)
  and PostgreSQL via the `postgres` extra, selected with `CHOKHIX_DATABASE_URL`.
  In-memory remains the zero-config default.
- SQLAlchemy 2.0 ORM model (`request_events`) and Alembic migrations, applied
  automatically on startup when a database is configured.
- `RequestStore` interface with in-memory and SQL implementations.
- Request history filtering, sorting, and pagination on
  `GET /admin/api/v1/requests` (method, path, status, auth type, auth result,
  time range).
- `GET /admin/api/v1/settings` returning non-secret runtime settings.
- Test suite now includes a SQLite-backed path that runs real migrations.
- Deployment and testing guide (`docs/deployment/`) covering local, Docker,
  Docker Compose, server/VM, Kubernetes, and cloud, with verification steps.

### Fixed

- API `Dockerfile`: copy the package before installing and include the Alembic
  migrations and `alembic.ini`, so the image builds and persistence works in
  containers.

### Added (foundation)

- Monorepo scaffolding: `apps/`, `services/`,
  `packages/`, `deploy/`, `docs/`, `scripts/`, `.github/`.
- FastAPI backend (`services/api`) with:
  - Health endpoints (`/health/live`, `/health/ready`).
  - No-auth test endpoint (`/api/v1/public`).
  - Auth-test endpoints for Basic, Bearer, API key, and custom-header schemes.
  - Safe request-inspection endpoint (`/api/v1/inspect`) with redaction and a
    body-size limit.
  - Modular `AuthProvider` contract, normalized `AuthResult`, and a registry.
  - In-memory request recorder with redaction, plus an admin history/stats API.
  - Unit and integration tests; Ruff lint/format configuration.
  - Dockerfile for the API.
- Project standard files: README, LICENSE (Apache-2.0), CONTRIBUTING,
  SECURITY, CODE_OF_CONDUCT, `.env.example`, `.gitignore`, `.gitattributes`,
  `.editorconfig`, Makefile, and `docker-compose.yml`.
- Documentation: architecture overview, development guide, and initial ADRs.
- Example clients (cURL, Python, Node) and a GitHub Actions CI workflow.

### Changed

- Removed the internal planning document and build journal from version control;
  they are kept as local notes only.
