# Chokhix

**Test your API client's authentication. Inspect every request. Simulate every failure.**

An open-source, self-hosted API authentication playground and request-inspection
server. Point your API client at Chokhix to test authentication behavior, see
exactly what your client sent (with secrets redacted), and simulate success and
failure responses, all without building a backend.

> Status: **early development.** See [`BUILD-LOG.md`](BUILD-LOG.md) for current
> progress and [`PROJECT_PLAN.md`](PROJECT_PLAN.md) for the full product and
> technical plan.

---

## What it does

- Test common HTTP authentication schemes against predictable endpoints
  (none, Basic, Bearer, API key, custom header).
- See what the client actually sent, with sensitive values redacted.
- Inspect request history (method, path, headers, query, IP, status, duration).
- Simulate success and failure responses (expanded over the roadmap).
- Run locally with Python today; Docker Compose and Kubernetes/AWS later.

## Architecture at a glance

| Component | Technology | Responsibility |
| --------- | ---------- | -------------- |
| API (`services/api`) | Python, FastAPI | Auth-test endpoints, request inspection, redaction, admin history API |
| Web (`apps/web`) | React + TypeScript | Dashboard: overview, request explorer, auth config (added over the roadmap) |
| Contracts (`packages/`) | OpenAPI | Shared, language-neutral API contract and example clients |

## Repository layout

```text
chokhix/
├── apps/web/                   # React + TypeScript dashboard (scaffolded later)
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
git clone <your-remote-url> chokhix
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

Example client snippets (Python, Node, cURL) are in
[`packages/clients/`](packages/clients/).

## Deploying beyond local

Local development is the first supported target. Container, Kubernetes, and AWS
targets are staged under [`deploy/`](deploy/) and filled in over the roadmap:

- `deploy/compose/` — Docker Compose (see the root `docker-compose.yml`).
- `deploy/helm/` — Kubernetes Helm chart.
- `deploy/terraform/aws/` — AWS infrastructure.

## Contributing

Read [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).
Architecture decisions are recorded as ADRs in [`docs/decisions/`](docs/decisions/).

## Security

Chokhix handles credentials by design, so safe defaults matter. Please report
vulnerabilities as described in [`SECURITY.md`](SECURITY.md).

## License

Licensed under the [Apache License 2.0](LICENSE).
