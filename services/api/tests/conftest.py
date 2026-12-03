"""Shared test fixtures."""

from __future__ import annotations

import base64

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


@pytest.fixture
def settings() -> Settings:
    return Settings(
        basic_username="demo",
        basic_password="demo-password",
        bearer_token="demo-bearer-token",
        api_key="demo-api-key",
        custom_header_value="demo-custom-value",
    )


@pytest.fixture
def client(settings: Settings) -> TestClient:
    app = create_app(settings)
    return TestClient(app)


@pytest.fixture
def basic_header() -> str:
    raw = base64.b64encode(b"demo:demo-password").decode("ascii")
    return f"Basic {raw}"
