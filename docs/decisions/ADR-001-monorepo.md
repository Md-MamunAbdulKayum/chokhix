# ADR-001: Monorepo in the BornikLens layout

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

Chokhix has a Python backend and a React frontend, with shared contracts and
multiple deployment targets (local, Docker, Kubernetes, AWS). PROJECT_PLAN
section 6 sketches a flat `backend/` + `frontend/` layout, but we want the same
conventions as the sibling BornikLens project so both repositories are familiar
to the same maintainers.

## Options considered

- Flat `backend/` + `frontend/` (as in PROJECT_PLAN section 6) — simple, but
  does not leave a natural home for shared contracts or staged deploy targets.
- BornikLens-style monorepo (`apps/`, `services/`, `packages/`, `deploy/`,
  `docs/`, `scripts/`) — consistent with the sibling project, scales to more
  services, and has first-class places for contracts and deployment.
- Multiple repositories — unnecessary overhead for a project this size.

## Decision

Use the BornikLens monorepo layout. The backend lives at `services/api`, the
dashboard at `apps/web`, shared contracts and example clients under `packages/`,
and staged deployment configs under `deploy/{compose,helm,terraform/aws}`.

## Consequences

- Consistent structure across BornikLens and Chokhix.
- Clear homes for the OpenAPI contract, example clients, and cloud deploy.
- Slightly deeper paths than the flat sketch; PROJECT_PLAN section 6 is now a
  historical sketch rather than the literal layout.

## Revisit when

The project outgrows a single deployable API and needs independently versioned
services, or if contributors find the layout burdensome.
