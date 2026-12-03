# Chokhix web dashboard

React + TypeScript + Vite dashboard for Chokhix. Not scaffolded yet; it is added
in a later milestone (see [`PROJECT_PLAN.md`](../../PROJECT_PLAN.md) M3).

Planned stack: React, TypeScript, Vite, Tailwind CSS, shadcn/ui, TanStack Query,
TanStack Table, Recharts, React Router.

Planned views:

- Overview (metrics and charts)
- Request explorer (filter, sort, paginate)
- Request detail inspector (overview / request / response / authentication)
- Authentication configuration
- Settings and documentation

The dashboard will consume the admin API under `/admin/api/v1` and the OpenAPI
contract in [`packages/api-contracts`](../../packages/api-contracts/).
