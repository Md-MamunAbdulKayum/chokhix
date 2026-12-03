"""Minimal Python client for the Chokhix API (standard library only).

Start the server first:
    cd services/api && uvicorn app.main:app --reload

Run:
    python python_client.py
"""

from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request

BASE = os.environ.get("CHOKHIX_BASE_URL", "http://127.0.0.1:8080")


def call(method: str, path: str, headers: dict[str, str] | None = None) -> None:
    url = f"{BASE}{path}"
    req = urllib.request.Request(url, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req) as resp:  # noqa: S310 - local, fixed host
            status = resp.status
            body = resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:  # non-2xx responses land here
        status = exc.code
        body = exc.read().decode("utf-8")
    try:
        body = json.dumps(json.loads(body), indent=2)
    except json.JSONDecodeError:
        pass
    print(f"\n>>> {method} {path}  ->  HTTP {status}")
    print(body)


def main() -> None:
    basic = base64.b64encode(b"demo:demo-password").decode("ascii")
    call("GET", "/health/ready")
    call("GET", "/api/v1/public")
    call("GET", "/api/v1/auth/basic", {"Authorization": f"Basic {basic}"})
    call("GET", "/api/v1/auth/bearer", {"Authorization": "Bearer wrong"})
    call("GET", "/api/v1/auth/bearer", {"Authorization": "Bearer demo-bearer-token"})
    call("GET", "/api/v1/auth/apikey", {"X-API-Key": "demo-api-key"})
    call("GET", "/api/v1/auth/custom-header", {"X-Chokhix-Auth": "demo-custom-value"})
    call(
        "GET",
        "/api/v1/inspect?token=secret&page=2",
        {"Authorization": "Bearer demo-bearer-token"},
    )
    call("GET", "/admin/api/v1/requests?limit=3")


if __name__ == "__main__":
    main()
