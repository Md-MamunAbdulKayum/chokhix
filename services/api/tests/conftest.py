"""Shared test fixtures."""

from __future__ import annotations

import base64
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app

_CREDS = {
    "basic_username": "demo",
    "basic_password": "demo-password",
    "bearer_token": "demo-bearer-token",
    "api_key": "demo-api-key",
    "custom_header_value": "demo-custom-value",
}


@pytest.fixture
def settings() -> Settings:
    return Settings(**_CREDS)


@pytest.fixture
def client(settings: Settings) -> TestClient:
    app = create_app(settings)
    return TestClient(app)


@pytest.fixture
def sql_settings(tmp_path: Path) -> Settings:
    db_path = (tmp_path / "chokhix_test.db").as_posix()
    return Settings(database_url=f"sqlite:///{db_path}", **_CREDS)


@pytest.fixture
def sql_client(sql_settings: Settings):
    """A TestClient backed by a temporary SQLite database.

    Used as a context manager so FastAPI's lifespan runs (which applies the
    Alembic migrations before the first request).
    """

    app = create_app(sql_settings)
    with TestClient(app) as client:
        yield client


@pytest.fixture
def basic_header() -> str:
    raw = base64.b64encode(b"demo:demo-password").decode("ascii")
    return f"Basic {raw}"
