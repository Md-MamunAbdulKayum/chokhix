# Local development

This guide takes a contributor from a fresh clone to a running server and green
checks. Chokhix has a FastAPI backend (`services/api`) and a React dashboard
(`apps/web`).

## Prerequisites

| Area | Needs |
| ---- | ----- |
| Backend (`services/api`) | Python 3.12+ |
| Frontend (`apps/web`) | Node.js 20+ and npm |
| Containers (optional) | Docker + Docker Compose |

## First steps

```bash
git clone <your-remote-url> chokhix
cd chokhix
cp .env.example .env         # optional; adjust if needed (.env is git-ignored)
```

## Run the backend

```bash
cd services/api
python -m venv .venv
# Windows PowerShell:  .venv\Scripts\Activate.ps1
# macOS/Linux:         source .venv/bin/activate
pip install -e ".[dev]"

uvicorn app.main:app --reload    # http://127.0.0.1:8080  (docs at /docs)
```

## Run the dashboard

With the backend running, start the web app in a second terminal:

```bash
cd apps/web
npm install
npm run dev     # http://localhost:5173
```

It proxies API calls to the backend, so no CORS setup is needed in development.

## Run checks

```bash
cd services/api
pytest -q
ruff check .
ruff format --check .
```

Or from the repository root with Make (targets skip gracefully if a component is
not scaffolded):

```bash
make api-test
make api-lint
make check
```

## Try it with a client

With the server running, see [`packages/clients/`](../../packages/clients/) for
cURL, Python, and Node examples, or:

```bash
curl http://127.0.0.1:8080/api/v1/public
curl -H "Authorization: Bearer demo-bearer-token" http://127.0.0.1:8080/api/v1/auth/bearer
```

## Where to look

- Architecture overview: [`docs/architecture/`](../architecture/)
- Implementation diagrams: [`docs/implementation/`](../implementation/)
- Deployment and testing guide: [`docs/deployment/`](../deployment/)
- Architecture decisions: [`docs/decisions/`](../decisions/)
- Backend details: [`services/api/README.md`](../../services/api/README.md)
- Notable changes: [`CHANGELOG.md`](../../CHANGELOG.md)

## Conventions

- Line endings are LF (enforced by `.gitattributes`); indentation per
  `.editorconfig` (4 spaces for Python).
- Keep pull requests small and focused. See [`CONTRIBUTING.md`](../../CONTRIBUTING.md).
- Never commit secrets and never log credential values. See
  [`SECURITY.md`](../../SECURITY.md).
