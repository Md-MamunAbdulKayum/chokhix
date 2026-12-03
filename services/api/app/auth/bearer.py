"""Bearer token authentication provider."""

from __future__ import annotations

from fastapi import Request

from app.auth.base import AuthResult
from app.core.config import Settings
from app.core.security import constant_time_equals

_CHALLENGE = 'Bearer realm="Chokhix"'


class BearerAuthProvider:
    """Validate ``Authorization: Bearer <token>`` credentials."""

    auth_type = "bearer"

    def __init__(self, settings: Settings) -> None:
        self._token = settings.bearer_token

    async def authenticate(self, request: Request) -> AuthResult:
        header = request.headers.get("Authorization")
        if not header:
            return AuthResult(
                auth_type=self.auth_type,
                authenticated=False,
                present=False,
                error_code="MISSING_TOKEN",
                error_message="No Authorization header was provided.",
                challenge=_CHALLENGE,
            )

        scheme, _, token = header.partition(" ")
        if scheme.lower() != "bearer" or not token.strip():
            return AuthResult(
                auth_type=self.auth_type,
                authenticated=False,
                present=True,
                error_code="MALFORMED_TOKEN",
                error_message="Authorization header is not a valid Bearer token.",
                challenge=f'{_CHALLENGE}, error="invalid_request"',
            )

        if constant_time_equals(token.strip(), self._token):
            return AuthResult(
                auth_type=self.auth_type,
                authenticated=True,
                present=True,
                principal="bearer-client",
            )

        return AuthResult(
            auth_type=self.auth_type,
            authenticated=False,
            present=True,
            error_code="INVALID_TOKEN",
            error_message="The provided token is invalid.",
            challenge=f'{_CHALLENGE}, error="invalid_token"',
        )
