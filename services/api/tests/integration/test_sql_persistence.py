"""Persistence tests against a real SQLite database.

The ``sql_client`` fixture applies Alembic migrations on startup, so these also
verify that migrations produce a working schema on SQLite.
"""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.core.redaction import REDACTED


def test_request_is_persisted_and_fetchable(sql_client: TestClient) -> None:
    resp = sql_client.get(
        "/api/v1/auth/bearer",
        headers={"Authorization": "Bearer demo-bearer-token"},
    )
    assert resp.status_code == 200
    request_id = resp.headers["X-Request-ID"]

    detail = sql_client.get(f"/admin/api/v1/requests/{request_id}")
    assert detail.status_code == 200
    body = detail.json()
    assert body["request_id"] == request_id
    assert body["auth_type"] == "bearer"
    assert body["auth_valid"] is True


def test_secrets_not_stored_in_db(sql_client: TestClient) -> None:
    sql_client.get(
        "/api/v1/auth/bearer",
        headers={"Authorization": "Bearer demo-bearer-token"},
    )
    page = sql_client.get("/admin/api/v1/requests")
    assert page.status_code == 200
    assert "demo-bearer-token" not in page.text
    assert REDACTED in page.text


def test_stats_from_db(sql_client: TestClient) -> None:
    sql_client.get("/api/v1/auth/bearer", headers={"Authorization": "Bearer demo-bearer-token"})
    sql_client.get("/api/v1/auth/bearer", headers={"Authorization": "Bearer wrong"})

    stats = sql_client.get("/admin/api/v1/stats").json()
    assert stats["successful_auth"] == 1
    assert stats["failed_auth"] == 1
    assert stats["auth_success_rate"] == 50.0


def test_clear_removes_all_rows(sql_client: TestClient) -> None:
    sql_client.get("/api/v1/public")
    cleared = sql_client.delete("/admin/api/v1/requests").json()["cleared"]
    assert cleared >= 1
    page = sql_client.get("/admin/api/v1/requests").json()
    # Only the list request itself may be recorded after the clear.
    assert page["total"] <= 1


def test_404_for_unknown_request(sql_client: TestClient) -> None:
    assert sql_client.get("/admin/api/v1/requests/req_does_not_exist").status_code == 404
