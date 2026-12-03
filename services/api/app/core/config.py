"""Application configuration.

Settings are loaded from environment variables (and an optional local ``.env``
file). Defaults are safe for local development only. Never ship the default
test credentials in a public or production deployment.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the Chokhix API.

    All values can be overridden via environment variables prefixed with
    ``CHOKHIX_`` (for example ``CHOKHIX_HOST=0.0.0.0``).
    """

    model_config = SettingsConfigDict(
        env_prefix="CHOKHIX_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ---- Server ----
    app_name: str = "Chokhix"
    environment: str = "local"
    # Bind to localhost by default (safe default; see SECURITY.md).
    host: str = "127.0.0.1"
    port: int = 8080
    # Comma-separated list of allowed CORS origins for the dashboard.
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    # ---- Request capture ----
    # Maximum number of request events kept in the in-memory recorder.
    # Persistent storage (SQLite/PostgreSQL) is introduced in a later milestone.
    max_recorded_events: int = 500
    # Reject request bodies larger than this many bytes on the inspect endpoint.
    max_request_body_bytes: int = 64 * 1024

    # ---- Default test credentials (LOCAL DEVELOPMENT ONLY) ----
    # These let you exercise the auth endpoints immediately after cloning.
    # Override or disable them before exposing the server beyond localhost.
    basic_username: str = "demo"
    basic_password: str = "demo-password"  # noqa: S105 - documented local default
    bearer_token: str = "demo-bearer-token"  # noqa: S105 - documented local default
    api_key: str = "demo-api-key"  # noqa: S105 - documented local default
    api_key_header: str = "X-API-Key"
    custom_header_name: str = "X-Chokhix-Auth"
    custom_header_value: str = "demo-custom-value"  # noqa: S105 - local default


@lru_cache
def get_settings() -> Settings:
    """Return a cached :class:`Settings` instance."""

    return Settings()
