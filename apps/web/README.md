# Chokhix web dashboard

React + TypeScript dashboard for the Chokhix authentication testing server. It
reads the admin API under `/admin/api/v1` to show live metrics, browse recorded
requests, inspect a single request, view server settings, and fire test requests
from a built-in playground.

## Stack

- React 18 + TypeScript
- Vite (dev server and build)
- Tailwind CSS v4
- TanStack Query (data fetching and caching)
- React Router (navigation)
- Recharts (charts)

## Views

- **Overview** — top-line auth metrics and a status-code chart.
- **Requests** — filter, sort, and paginate recorded events; open one for detail.
- **Playground** — send a request to any auth endpoint and inspect the response.
- **Settings** — read-only view of the server's non-secret configuration.

## Development

```bash
npm install
npm run dev     # http://localhost:5173
```

The dev server proxies `/api`, `/admin`, and `/health` to the backend so the
browser talks to a single origin (no CORS). Point it at a non-default backend
with an environment variable:

```bash
VITE_PROXY_TARGET=http://127.0.0.1:9000 npm run dev
```

Start the API first (see [`services/api`](../../services/api/)):

```bash
cd ../../services/api
uvicorn app.main:app --port 8080
```

## Build and lint

```bash
npm run build   # type-check + production bundle into dist/
npm run lint
npm run preview # serve the built bundle locally
```

## Production

When the dashboard is served from the same origin as the API, relative API
paths just work. If it is hosted separately, set `VITE_API_BASE` at build time
to the API's base URL. The provided [`Dockerfile`](./Dockerfile) builds the
static bundle and serves it with nginx, proxying API paths to the `api` service
(see the root [`docker-compose.yml`](../../docker-compose.yml)).
