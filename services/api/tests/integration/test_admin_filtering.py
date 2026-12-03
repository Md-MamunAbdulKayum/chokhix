"""Filtering, sorting, and pagination on the admin request history."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def seeded(client: TestClient) -> TestClient:
    # Clear any noise, then generate a known mix of requests.
    client.delete("/admin/api/v1/requests")
    client.get("/api/v1/public")
    client.get("/api/v1/auth/bearer", headers={"Authorization": "Bearer demo-bearer-token"})
    client.get("/api/v1/auth/bearer", headers={"Authorization": "Bearer wrong"})
    client.get("/api/v1/auth/apikey", headers={"X-API-Key": "demo-api-key"})
    client.post("/api/v1/auth/basic")  # 401 missing
    return client


def test_filter_by_method(seeded: TestClient) -> None:
    page = seeded.get("/admin/api/v1/requests?method=POST").json()
    assert page["total"] >= 1
    assert all(item["method"] == "POST" for item in page["items"])


def test_filter_by_path_substring(seeded: TestClient) -> None:
    page = seeded.get("/admin/api/v1/requests?path=auth/bearer").json()
    assert page["total"] >= 2
    assert all("auth/bearer" in item["path"] for item in page["items"])


def test_filter_by_status(seeded: TestClient) -> None:
    page = seeded.get("/admin/api/v1/requests?response_status=401").json()
    assert all(item["response_status"] == 401 for item in page["items"])


def test_filter_by_auth_type_and_result(seeded: TestClient) -> None:
    page = seeded.get("/admin/api/v1/requests?auth_type=bearer&auth_valid=false").json()
    assert page["total"] >= 1
    assert all(
        item["auth_type"] == "bearer" and item["auth_valid"] is False for item in page["items"]
    )


def test_pagination(seeded: TestClient) -> None:
    first = seeded.get("/admin/api/v1/requests?limit=2&offset=0").json()
    assert first["limit"] == 2
    assert len(first["items"]) <= 2
    assert first["total"] >= 3


def test_sort_by_status_asc(seeded: TestClient) -> None:
    page = seeded.get("/admin/api/v1/requests?sort=response_status&order=asc").json()
    statuses = [item["response_status"] for item in page["items"]]
    assert statuses == sorted(statuses)


def test_invalid_sort_falls_back(seeded: TestClient) -> None:
    # An unknown sort field must not error; it falls back to created_at.
    resp = seeded.get("/admin/api/v1/requests?sort=drop_table")
    assert resp.status_code == 200
