# Docker Compose deployment

Local and simple single-host deployment uses the root
[`docker-compose.yml`](../../docker-compose.yml):

```bash
docker compose up -d --build api
# with PostgreSQL (later persistence milestone):
docker compose --profile db up -d
```

The API image is built from [`services/api/Dockerfile`](../../services/api/Dockerfile)
and runs as a non-root user with a readiness healthcheck.

Environment-specific Compose overlays (for example a production-like file with a
reverse proxy and TLS) will be added here as the deployment story matures.
