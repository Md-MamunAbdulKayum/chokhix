"""Tests for inspection, recording, redaction, and the admin history API."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.redaction import REDACTED


def test_inspect_redacts_sensitive_headers(client: TestClient) -> None:
    resp = client.get(
        "/api/v1/inspect?token=super-secret&page=2",
        headers={
            "Authorization": "Bearer should-not-appear",
            "X-API-Key": "should-not-appear",
            "X-Custom": "visible",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["headers"]["authorization"] == REDACTED
    assert body["headers"]["x-api-key"] == REDACTED
    assert body["headers"]["x-custom"] == "visible"
    assert body["query_params"]["token"] == REDACTED
    assert body["query_params"]["page"] == "2"


def test_history_records_requests_without_secrets(client: TestClient) -> None:
    client.get("/api/v1/auth/bearer", headers={"Authorization": "Bearer demo-bearer-token"})

    resp = client.get("/admin/api/v1/requests")
    assert resp.status_code == 200
    page = resp.json()
    assert page["total"] >= 1

    # The recorded Authorization header must be redacted everywhere.
    serialized = resp.text
    assert "demo-bearer-token" not in serialized
    assert REDACTED in serialized


def test_stats_counts_auth_outcomes(client: TestClient) -> None:
    client.get("/api/v1/auth/bearer", headers={"Authorization": "Bearer demo-bearer-token"})
    client.get("/api/v1/auth/bearer", headers={"Authorization": "Bearer wrong"})

    resp = client.get("/admin/api/v1/stats")
    assert resp.status_code == 200
    stats = resp.json()
    assert stats["successful_auth"] >= 1
    assert stats["failed_auth"] >= 1


def test_clear_history(client: TestClient) -> None:
    client.get("/api/v1/public")
    assert client.delete("/admin/api/v1/requests").status_code == 200
    page = client.get("/admin/api/v1/requests").json()
    # Only the list request itself may remain after clearing.
    assert page["total"] <= 1
