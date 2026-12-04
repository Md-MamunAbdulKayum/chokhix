# Chokhix

**Test your API client's authentication. Inspect every request. Simulate every failure.**

An open-source, self-hosted API authentication playground and request-inspection
server. Point your API client at Chokhix to test authentication behavior, see
exactly what your client sent (with secrets redacted), and simulate success and
failure responses, all without building a backend.

> Status: **early development.** See [`CHANGELOG.md`](CHANGELOG.md) for notable
> changes and [`docs/`](docs/) for architecture and development guides.

## Screenshots

### Overview

![Overview showing auth metrics and client requests by scheme](docs/images/overview.png)

### Requests

![Request history with an invalid bearer call open and the authorization header redacted](docs/images/requests.png)

### Playground

![Playground after sending a valid bearer token](docs/images/playground.png)

### Settings

![Server settings, including the in-memory storage notice](docs/images/settings.png)

---

## What it does

- Test common HTTP authentication schemes against predictable endpoints
  (none, Basic, Bearer, API key, custom header).
- See what the client actually sent, with sensitive values redacted.
- Inspect request history (method, path, headers, query, IP, status, duration).
- Filter, sort, and paginate history; see aggregate auth stats.
- Persist history to SQLite (default embedded) or PostgreSQL, or keep it in
  memory for a zero-config run.
- Run locally with Python today; Docker Compose and Kubernetes/AWS later.

## Architecture at a glance

| Component | Technology | Responsibility |
| --------- | ---------- | -------------- |
| API (`services/api`) | Python, FastAPI | Auth-test endpoints, request inspection, redaction, admin history API |
| Web (`apps/web`) | React + TypeScript | Dashboard: overview, request explorer/inspector, playground, settings |
| Contracts (`packages/`) | OpenAPI | Shared, language-neutral API contract and example clients |

## Repository layout

```text
chokhix/
├── apps/web/                   # React + TypeScript dashboard (Vite)
├── services/api/               # FastAPI backend (auth endpoints, inspection, history)
├── packages/
│   ├── api-contracts/          # OpenAPI spec
│   └── clients/                # Example clients (curl, Python, Node)
├── deploy/                     # compose, helm (K8s), terraform/aws
├── docs/                       # architecture, decisions (ADRs), development
└── scripts/
```

## Quick start (local, no Docker required)

Prerequisites: Python 3.12+.

```bash
git clone https://github.com/Md-MamunAbdulKayum/chokhix.git chokhix
cd chokhix/services/api

python -m venv .venv
# Windows PowerShell:  .venv\Scripts\Activate.ps1
# macOS/Linux:         source .venv/bin/activate
pip install -e ".[dev]"

uvicorn app.main:app --reload   # serves http://127.0.0.1:8080
```

Then try it with any HTTP client. Default local test credentials live in
[`services/api/README.md`](services/api/README.md).

```bash
# no-auth connectivity check
curl http://127.0.0.1:8080/api/v1/public

# valid Bearer token -> 200
curl -H "Authorization: Bearer demo-bearer-token" http://127.0.0.1:8080/api/v1/auth/bearer

# invalid token -> 401 with a normalized error
curl -i -H "Authorization: Bearer wrong" http://127.0.0.1:8080/api/v1/auth/bearer

# see what your client sent (secrets redacted)
curl "http://127.0.0.1:8080/api/v1/inspect?token=secret" -H "Authorization: Bearer x"

# recorded request history
curl http://127.0.0.1:8080/admin/api/v1/requests
```

Interactive API docs: <http://127.0.0.1:8080/docs>.

### Dashboard

With the API running, start the web dashboard in a second terminal:

```bash
cd apps/web
npm install
npm run dev     # http://localhost:5173
```

It proxies API calls to the backend, so overview metrics, the request explorer,
the playground, and settings all work against your local server. See
[`apps/web/README.md`](apps/web/README.md) for details.

Example client snippets (Python, Node, cURL) are in
[`packages/clients/`](packages/clients/).

By default history is in memory. To persist it across restarts, set a database
URL before starting the server:

```bash
export CHOKHIX_DATABASE_URL=sqlite:///./chokhix.db   # PowerShell: $env:CHOKHIX_DATABASE_URL='sqlite:///./chokhix.db'
```

Migrations run automatically on startup. See
[`services/api/README.md`](services/api/README.md) for PostgreSQL and manual
migration commands.

## Deploying beyond local

See the [deployment and testing guide](docs/deployment/README.md) for running
Chokhix on your local machine, a server/VM, Docker, Kubernetes, or a cloud
container service, plus how to verify each deployment.

Deployment configs are staged under [`deploy/`](deploy/):

- `deploy/compose/`: Docker Compose (see the root `docker-compose.yml`).
- `deploy/helm/`: Kubernetes Helm chart (planned; plain manifests work today).
- `deploy/terraform/aws/`: AWS infrastructure (planned).

## Contributing

Read [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).
Architecture decisions are recorded as ADRs in [`docs/decisions/`](docs/decisions/).

## Security

Chokhix handles credentials by design, so safe defaults matter. Please report
vulnerabilities as described in [`SECURITY.md`](SECURITY.md).

## License

Licensed under the [Apache License 2.0](LICENSE).
