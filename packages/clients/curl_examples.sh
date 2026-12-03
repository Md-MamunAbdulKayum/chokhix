#!/usr/bin/env bash
# Exercise the Chokhix API with curl. Start the server first:
#   cd services/api && uvicorn app.main:app --reload
set -euo pipefail

BASE="${CHOKHIX_BASE_URL:-http://127.0.0.1:8080}"
BASIC=$(printf 'demo:demo-password' | base64)

echo "== health/ready =="
curl -s "$BASE/health/ready"; echo

echo "== public (no auth) =="
curl -s "$BASE/api/v1/public"; echo

echo "== basic (valid) =="
curl -s -H "Authorization: Basic $BASIC" "$BASE/api/v1/auth/basic"; echo

echo "== bearer (invalid -> 401) =="
curl -s -o /dev/null -w "HTTP %{http_code}\n" -H "Authorization: Bearer wrong" "$BASE/api/v1/auth/bearer"

echo "== apikey (valid) =="
curl -s -H "X-API-Key: demo-api-key" "$BASE/api/v1/auth/apikey"; echo

echo "== custom header (valid) =="
curl -s -H "X-Chokhix-Auth: demo-custom-value" "$BASE/api/v1/auth/custom-header"; echo

echo "== inspect (secrets redacted) =="
curl -s -H "Authorization: Bearer demo-bearer-token" "$BASE/api/v1/inspect?token=secret&page=2"; echo

echo "== history =="
curl -s "$BASE/admin/api/v1/requests?limit=3"; echo
