"""Custom header key/value authentication provider.

Validates an arbitrary configured header name against an expected value. Useful
for testing bespoke authentication schemes that do not fit a standard model.
"""

from __future__ import annotations

from fastapi import Request

from app.auth.base import AuthResult
from app.core.config import Settings
from app.core.security import constant_time_equals


class CustomHeaderAuthProvider:
    """Validate a configured custom header name/value pair."""

    auth_type = "custom-header"

    def __init__(self, settings: Settings) -> None:
        self._header_name = settings.custom_header_name
        self._expected_value = settings.custom_header_value

    async def authenticate(self, request: Request) -> AuthResult:
        provided = request.headers.get(self._header_name)
        if not provided:
            return AuthResult(
                auth_type=self.auth_type,
                authenticated=False,
                present=False,
                error_code="MISSING_HEADER",
                error_message=f"No {self._header_name} header was provided.",
            )

        if constant_time_equals(provided, self._expected_value):
            return AuthResult(
                auth_type=self.auth_type,
                authenticated=True,
                present=True,
                principal="custom-header-client",
            )

        return AuthResult(
            auth_type=self.auth_type,
            authenticated=False,
            present=True,
            error_code="INVALID_HEADER_VALUE",
            error_message="The provided header value is invalid.",
        )
