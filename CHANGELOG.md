# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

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
