"""API key authentication provider.

The key is read from a configurable header (default ``X-API-Key``). A query
parameter fallback is intentionally not enabled by default because query
strings are more likely to be logged by intermediaries.
"""

from __future__ import annotations

from fastapi import Request

from app.auth.base import AuthResult
from app.core.config import Settings
from app.core.security import constant_time_equals


class ApiKeyAuthProvider:
    """Validate an API key supplied in a configurable request header."""

    auth_type = "apikey"

    def __init__(self, settings: Settings) -> None:
        self._header_name = settings.api_key_header
        self._api_key = settings.api_key

    async def authenticate(self, request: Request) -> AuthResult:
        provided = request.headers.get(self._header_name)
        if not provided:
            return AuthResult(
                auth_type=self.auth_type,
                authenticated=False,
                present=False,
                error_code="MISSING_API_KEY",
                error_message=f"No {self._header_name} header was provided.",
            )

        if constant_time_equals(provided, self._api_key):
            return AuthResult(
                auth_type=self.auth_type,
                authenticated=True,
                present=True,
                principal="api-key-client",
            )

        return AuthResult(
            auth_type=self.auth_type,
            authenticated=False,
            present=True,
            error_code="INVALID_API_KEY",
            error_message="The provided API key is invalid.",
        )
