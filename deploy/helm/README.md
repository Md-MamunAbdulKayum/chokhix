# Kubernetes (Helm) deployment

A Helm chart for deploying Chokhix to Kubernetes will live here.

Planned contents:

- `Chart.yaml`, `values.yaml`
- Deployment, Service, and Ingress templates for the API
- Liveness/readiness probes wired to `/health/live` and `/health/ready`
- Secret and ConfigMap wiring for `CHOKHIX_*` settings
- Optional PostgreSQL dependency (or external database configuration)

Not implemented yet. Local (`uvicorn`) and Docker Compose are the currently
supported targets; this is the first cloud target on the roadmap.
