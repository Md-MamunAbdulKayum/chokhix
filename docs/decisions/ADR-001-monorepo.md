# ADR-001: Monorepo layout

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

Chokhix has a Python backend and a React frontend, with shared contracts and
multiple deployment targets (local, Docker, Kubernetes, AWS). A flat
`backend/` + `frontend/` layout is simple, but we need first-class places for
shared API contracts, example clients, and staged cloud deployment configs
without splitting into many repositories.

## Options considered

- Flat `backend/` + `frontend/`: simple, but does not leave a natural home for
  shared contracts or staged deploy targets.
- Multi-app monorepo (`apps/`, `services/`, `packages/`, `deploy/`, `docs/`,
  `scripts/`): scales to more services, and has clear homes for contracts and
  deployment.
- Multiple repositories: unnecessary overhead for a project this size.

## Decision

Use a multi-app monorepo layout. The backend lives at `services/api`, the
dashboard at `apps/web`, shared contracts and example clients under `packages/`,
and staged deployment configs under `deploy/{compose,helm,terraform/aws}`.

## Consequences

- Clear homes for the OpenAPI contract, example clients, and cloud deploy.
- Slightly deeper paths than a flat `backend/` + `frontend/` layout.

## Revisit when

The project outgrows a single deployable API and needs independently versioned
services, or if contributors find the layout burdensome.