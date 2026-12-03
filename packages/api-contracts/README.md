# API contracts

Shared, language-neutral API contract for Chokhix.

FastAPI generates an OpenAPI document at runtime; while the server is running it
is available at:

- JSON: <http://127.0.0.1:8080/openapi.json>
- Swagger UI: <http://127.0.0.1:8080/docs>
- ReDoc: <http://127.0.0.1:8080/redoc>

A committed `openapi.json` snapshot and generated clients land here as the API
stabilizes. To export the current spec:

```bash
cd services/api
python -c "import json; from app.main import app; print(json.dumps(app.openapi(), indent=2))" \
  > ../../packages/api-contracts/openapi.json
```
