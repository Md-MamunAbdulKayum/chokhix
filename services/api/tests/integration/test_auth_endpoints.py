"""Integration tests for the auth-test endpoints.

Each scheme is exercised with valid, invalid, malformed, and missing
credentials, matching the acceptance criteria for the Auth API milestone.
"""

from __future__ import annotations

import base64

from fastapi.testclient import TestClient


def test_public_always_succeeds(client: TestClient) -> None:
    resp = client.get("/api/v1/public")
    assert resp.status_code == 200
    body = resp.json()
    assert body["success"] is True
    assert body["auth_type"] == "none"
    assert body["request_id"].startswith("req_")


# ---- Basic ----


def test_basic_valid(client: TestClient, basic_header: str) -> None:
    resp = client.get("/api/v1/auth/basic", headers={"Authorization": basic_header})
    assert resp.status_code == 200
    assert resp.json()["authenticated"] is True


def test_basic_invalid(client: TestClient) -> None:
    bad = base64.b64encode(b"demo:wrong").decode("ascii")
    resp = client.get("/api/v1/auth/basic", headers={"Authorization": f"Basic {bad}"})
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "INVALID_CREDENTIALS"
    assert "WWW-Authenticate" in resp.headers


def test_basic_malformed(client: TestClient) -> None:
    resp = client.get("/api/v1/auth/basic", headers={"Authorization": "Basic not-base64!!"})
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "MALFORMED_CREDENTIALS"


def test_basic_missing(client: TestClient) -> None:
    resp = client.get("/api/v1/auth/basic")
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "MISSING_CREDENTIALS"


# ---- Bearer ----


def test_bearer_valid(client: TestClient) -> None:
    resp = client.get(
        "/api/v1/auth/bearer",
        headers={"Authorization": "Bearer demo-bearer-token"},
    )
    assert resp.status_code == 200
    assert resp.json()["authenticated"] is True


def test_bearer_invalid(client: TestClient) -> None:
    resp = client.get("/api/v1/auth/bearer", headers={"Authorization": "Bearer nope"})
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "INVALID_TOKEN"


def test_bearer_malformed(client: TestClient) -> None:
    resp = client.get("/api/v1/auth/bearer", headers={"Authorization": "Bearer "})
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "MALFORMED_TOKEN"


def test_bearer_missing(client: TestClient) -> None:
    resp = client.get("/api/v1/auth/bearer")
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "MISSING_TOKEN"


# ---- API key ----


def test_apikey_valid(client: TestClient) -> None:
    resp = client.get("/api/v1/auth/apikey", headers={"X-API-Key": "demo-api-key"})
    assert resp.status_code == 200
    assert resp.json()["authenticated"] is True


def test_apikey_invalid(client: TestClient) -> None:
    resp = client.get("/api/v1/auth/apikey", headers={"X-API-Key": "wrong"})
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "INVALID_API_KEY"


def test_apikey_missing(client: TestClient) -> None:
    resp = client.get("/api/v1/auth/apikey")
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "MISSING_API_KEY"


# ---- Custom header ----


def test_custom_header_valid(client: TestClient) -> None:
    resp = client.get(
        "/api/v1/auth/custom-header",
        headers={"X-Chokhix-Auth": "demo-custom-value"},
    )
    assert resp.status_code == 200
    assert resp.json()["authenticated"] is True


def test_custom_header_invalid(client: TestClient) -> None:
    resp = client.get("/api/v1/auth/custom-header", headers={"X-Chokhix-Auth": "wrong"})
    assert resp.status_code == 401
    assert resp.json()["error"]["code"] == "INVALID_HEADER_VALUE"
