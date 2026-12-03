"""Admin settings endpoint."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_settings_backend_memory(client: TestClient) -> None:
    body = client.get("/admin/api/v1/settings").json()
    assert body["persistence_backend"] == "memory"
    assert body["api_key_header"] == "X-API-Key"


def test_settings_backend_sqlite(sql_client: TestClient) -> None:
    body = sql_client.get("/admin/api/v1/settings").json()
    assert body["persistence_backend"] == "sqlite"


def test_settings_exposes_no_secrets(client: TestClient) -> None:
    text = client.get("/admin/api/v1/settings").text
    for secret in ("demo-password", "demo-bearer-token", "demo-api-key", "demo-custom-value"):
        assert secret not in text
