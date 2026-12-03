# Deploying and testing Chokhix

This guide shows how to run Chokhix on your **local machine**, a **server/VM**,
or a **cloud/Kubernetes** environment, and how to verify it works. The steps
below focus on the backend service (`services/api`). The optional React
dashboard (`apps/web`) ships as a separate container; see Docker Compose and
[`apps/web/README.md`](../../apps/web/README.md) to run it alongside the API.

Pick the option that fits you:

| Option | Best for | Status |
| ------ | -------- | ------ |
| [A. Local (Python)](#a-local-machine-python) | Trying it out, development | Supported |
| [B. Docker (one container)](#b-docker-single-container) | A quick, isolated run | Supported |
| [C. Docker Compose](#c-docker-compose) | Local stack or a single server | Supported |
| [D. Server / VM](#d-server--vm) | A shared internal instance | Supported |
| [E. Kubernetes](#e-kubernetes) | Cluster deployments | Plain manifests work; Helm chart planned |
| [F. Cloud](#f-cloud-aws--gcp--azure) | AWS / GCP / Azure | Container services work; Terraform planned |

> Read [Before you start](#before-you-start-security) first: Chokhix handles
> credentials, and some protections are not implemented yet.

---

## Before you start (security)

Chokhix is a testing tool. Keep these in mind before exposing it to anyone else:

- **The admin API is not authenticated yet.** Anyone who can reach
  `/admin/api/v1/*` can read and clear request history. Restrict network access
  (localhost, private network, VPN, or an auth proxy) until admin auth ships.
- **Change the default test credentials.** The defaults (`demo` / `demo-*`) are
  for local trials only. Set your own via `CHOKHIX_*` variables.
- **Secrets are redacted before storage/logging**, but treat the host as
  sensitive anyway.
- **Use TLS** when traffic leaves the machine (put a reverse proxy or ingress in
  front; see Option D/E).
- **Set `CHOKHIX_CORS_ORIGINS`** to your dashboard origin(s) when you add the UI.

---

## Configuration reference

All settings are environment variables prefixed with `CHOKHIX_`.

| Variable | Default | Purpose |
| -------- | ------- | ------- |
| `CHOKHIX_HOST` | `127.0.0.1` | Bind address. Use `0.0.0.0` in containers/servers. |
| `CHOKHIX_PORT` | `8080` | Listen port. |
| `CHOKHIX_ENVIRONMENT` | `local` | Free-form environment label. |
| `CHOKHIX_CORS_ORIGINS` | `["http://localhost:5173"]` | JSON array of allowed dashboard origins. |
| `CHOKHIX_DATABASE_URL` | unset | Unset = in-memory. Set to persist (see [Persistence](#persistence)). |
| `CHOKHIX_RUN_MIGRATIONS_ON_STARTUP` | `true` | Apply Alembic migrations on startup when a DB is set. |
| `CHOKHIX_MAX_RECORDED_EVENTS` | `500` | In-memory history cap (ignored when a DB is set). |
| `CHOKHIX_MAX_REQUEST_BODY_BYTES` | `65536` | Inspect-endpoint body size limit. |
| `CHOKHIX_BASIC_USERNAME` / `CHOKHIX_BASIC_PASSWORD` | `demo` / `demo-password` | Basic-auth test credential. |
| `CHOKHIX_BEARER_TOKEN` | `demo-bearer-token` | Bearer test token. |
| `CHOKHIX_API_KEY` / `CHOKHIX_API_KEY_HEADER` | `demo-api-key` / `X-API-Key` | API-key test value and header. |
| `CHOKHIX_CUSTOM_HEADER_NAME` / `CHOKHIX_CUSTOM_HEADER_VALUE` | `X-Chokhix-Auth` / `demo-custom-value` | Custom-header test pair. |

> `CHOKHIX_CORS_ORIGINS` is a list, so it must be JSON, for example:
> `CHOKHIX_CORS_ORIGINS=["https://dash.example.com"]`.

---

## A. Local machine (Python)

Prerequisites: Python 3.12+.

```bash
cd services/api
python -m venv .venv
# Windows PowerShell:  .venv\Scripts\Activate.ps1
# macOS/Linux:         source .venv/bin/activate
pip install -e ".[dev]"

uvicorn app.main:app --reload        # http://127.0.0.1:8080
```

Persist history to a local SQLite file (optional):

```bash
# macOS/Linux
export CHOKHIX_DATABASE_URL=sqlite:///./chokhix.db
# Windows PowerShell
$env:CHOKHIX_DATABASE_URL='sqlite:///./chokhix.db'

uvicorn app.main:app            # migrations run automatically on startup
```

Jump to [Testing your deployment](#testing-your-deployment).

---

## B. Docker (single container)

Prerequisites: Docker.

```bash
cd services/api
docker build -t chokhix-api:0.1.0 .

# In-memory (no persistence):
docker run --rm -p 8080:8080 \
  -e CHOKHIX_BEARER_TOKEN=change-me \
  chokhix-api:0.1.0
```

Persist to SQLite on a mounted volume (note the four slashes for an absolute
path, and that the container runs as uid 10001, so the volume must be writable):

```bash
docker volume create chokhix-data
docker run --rm -p 8080:8080 \
  -e CHOKHIX_DATABASE_URL=sqlite:////data/chokhix.db \
  -v chokhix-data:/data \
  chokhix-api:0.1.0
```

---

## C. Docker Compose

The repository root ships a `docker-compose.yml` with the `api` service and an
optional PostgreSQL service behind the `db` profile.

```bash
# from the repository root
cp .env.example .env            # adjust credentials/ports

# API only (in-memory history):
docker compose up -d --build api

# API + PostgreSQL (durable history):
docker compose --profile db up -d --build
# then point the API at PostgreSQL by setting in .env:
#   CHOKHIX_DATABASE_URL=postgresql+psycopg://chokhix:chokhix@postgres:5432/chokhix

docker compose logs -f api      # follow logs
docker compose down             # stop
```

To persist with SQLite instead of PostgreSQL, add a volume and database URL to
the `api` service in `docker-compose.yml`:

```yaml
    environment:
      CHOKHIX_DATABASE_URL: sqlite:////data/chokhix.db
    volumes:
      - chokhix-data:/data
```

---

## D. Server / VM

Two common approaches on a Linux VM:

### D1. Docker Compose on the VM

Install Docker, copy the repo (or just `docker-compose.yml` plus a built image),
set a real `.env`, and run as in Option C. Front it with a reverse proxy for
TLS (example with Caddy):

```text
chokhix.example.com {
    reverse_proxy 127.0.0.1:8080
}
```

Keep `/admin` restricted (separate hostname, IP allow-list, or basic-auth at the
proxy) until admin auth ships.

### D2. systemd + virtualenv (no Docker)

```ini
# /etc/systemd/system/chokhix.service
[Unit]
Description=Chokhix API
After=network.target

[Service]
User=chokhix
WorkingDirectory=/opt/chokhix/services/api
Environment=CHOKHIX_HOST=127.0.0.1
Environment=CHOKHIX_PORT=8080
Environment=CHOKHIX_DATABASE_URL=sqlite:////var/lib/chokhix/chokhix.db
ExecStart=/opt/chokhix/services/api/.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8080
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

```bash
sudo mkdir -p /var/lib/chokhix && sudo chown chokhix /var/lib/chokhix
sudo systemctl daemon-reload
sudo systemctl enable --now chokhix
```

Bind to `127.0.0.1` and expose only through the TLS reverse proxy.

---

## E. Kubernetes

A first-class Helm chart is on the roadmap (`deploy/helm/`). Until then, the
container image works with plain manifests. Create a Secret for configuration,
then a Deployment and Service with health probes:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: chokhix-config
type: Opaque
stringData:
  CHOKHIX_BEARER_TOKEN: "change-me"
  CHOKHIX_API_KEY: "change-me"
  CHOKHIX_DATABASE_URL: "postgresql+psycopg://chokhix:chokhix@chokhix-postgres:5432/chokhix"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: chokhix-api
spec:
  replicas: 1          # use 1 with SQLite; scale out only with PostgreSQL
  selector:
    matchLabels: { app: chokhix-api }
  template:
    metadata:
      labels: { app: chokhix-api }
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
      containers:
        - name: api
          image: ghcr.io/your-org/chokhix-api:0.1.0   # your built/pushed image
          ports:
            - containerPort: 8080
          envFrom:
            - secretRef: { name: chokhix-config }
          readinessProbe:
            httpGet: { path: /health/ready, port: 8080 }
            initialDelaySeconds: 5
          livenessProbe:
            httpGet: { path: /health/live, port: 8080 }
            initialDelaySeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: chokhix-api
spec:
  selector: { app: chokhix-api }
  ports:
    - port: 80
      targetPort: 8080
```

```bash
kubectl apply -f chokhix.yaml
kubectl port-forward svc/chokhix-api 8080:80   # test locally
```

Expose it with an Ingress (and TLS) for real traffic. Use PostgreSQL (not
SQLite) if you run more than one replica, since SQLite is single-node.

---

## F. Cloud (AWS / GCP / Azure)

The same image runs on any container platform. First-class Terraform for AWS is
on the roadmap (`deploy/terraform/aws/`); today the pattern is:

1. Build and push the image to a registry (ECR, Artifact Registry, ACR, GHCR):

   ```bash
   cd services/api
   docker build -t <registry>/chokhix-api:0.1.0 .
   docker push <registry>/chokhix-api:0.1.0
   ```

2. Run it on a managed container service and set the `CHOKHIX_*` variables
   (store secrets in the platform's secret manager):
   - **AWS:** ECS Fargate, App Runner, or EKS (see Option E).
   - **GCP:** Cloud Run or GKE.
   - **Azure:** Container Apps or AKS.

3. Use a **managed database** for durable history, for example AWS RDS for
   PostgreSQL, and set
   `CHOKHIX_DATABASE_URL=postgresql+psycopg://USER:PASS@HOST:5432/DB`.

4. Put it behind the platform load balancer / ingress with TLS, and wire health
   checks to `/health/ready` (readiness) and `/health/live` (liveness).

---

## Persistence

| `CHOKHIX_DATABASE_URL` | Backend | Durable? | Notes |
| ---------------------- | ------- | -------- | ----- |
| unset | In-memory ring buffer | No | Zero-config; lost on restart; capped by `MAX_RECORDED_EVENTS`. |
| `sqlite:///./chokhix.db` | SQLite file | Yes | Single node. Mount a volume in containers. |
| `postgresql+psycopg://...` | PostgreSQL | Yes | Multi-node friendly. Needs the `postgres` extra: `pip install -e ".[dev,postgres]"`. |

Migrations (Alembic) run automatically on startup when a database URL is set.
To run them manually:

```bash
cd services/api
CHOKHIX_DATABASE_URL=sqlite:///./chokhix.db alembic upgrade head
```

---

## Health checks

| Endpoint | Use |
| -------- | --- |
| `GET /health/live` | Liveness probe (process is up). |
| `GET /health/ready` | Readiness probe (ready to serve). |

Both return `200` with a small JSON body.

---

## Testing your deployment

Replace `$BASE` with your URL (for example `http://127.0.0.1:8080`).

```bash
BASE=http://127.0.0.1:8080

# 1. Health
curl "$BASE/health/ready"

# 2. No-auth connectivity
curl "$BASE/api/v1/public"

# 3. Valid Bearer -> 200
curl -H "Authorization: Bearer demo-bearer-token" "$BASE/api/v1/auth/bearer"

# 4. Invalid Bearer -> 401 with a normalized error
curl -i -H "Authorization: Bearer wrong" "$BASE/api/v1/auth/bearer"

# 5. See what your client sent (secrets redacted)
curl -H "Authorization: Bearer x" "$BASE/api/v1/inspect?token=secret&page=2"

# 6. History, stats, and settings
curl "$BASE/admin/api/v1/requests?auth_type=bearer&auth_valid=false"
curl "$BASE/admin/api/v1/stats"
curl "$BASE/admin/api/v1/settings"
```

On Windows PowerShell use `curl.exe` (not the `curl` alias). Ready-made scripts
and Python/Node clients are in [`packages/clients/`](../../packages/clients/).

**What good looks like:**

- Step 3 returns `"authenticated": true`.
- Step 4 returns HTTP `401` and a `WWW-Authenticate` header.
- Step 5 shows `token` and `authorization` as `[REDACTED]`.
- Step 6 shows your requests in history, with `persistence_backend` reflecting
  your storage choice, and no secret values anywhere in the output.

Verify persistence (when using SQLite/PostgreSQL): send a few requests, restart
the server/container, and confirm `/admin/api/v1/stats` still counts them.

---

## Troubleshooting

| Symptom | Likely cause / fix |
| ------- | ------------------ |
| Can't reach the server from another machine | Still bound to `127.0.0.1`. Set `CHOKHIX_HOST=0.0.0.0` (containers already do). |
| History empties after restart | No database configured. Set `CHOKHIX_DATABASE_URL`. |
| `readonly database` / permission error with SQLite in a container | Volume not writable by uid `10001`. Fix volume ownership or use a Postgres URL. |
| `CHOKHIX_CORS_ORIGINS` ignored or errors | It must be a JSON array, e.g. `["https://dash.example.com"]`. |
| Browser dashboard blocked by CORS | Add its origin to `CHOKHIX_CORS_ORIGINS`. |
| Admin endpoints reachable by others | Expected for now (no admin auth yet). Restrict network access. |
