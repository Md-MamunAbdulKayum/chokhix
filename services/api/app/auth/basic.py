"""HTTP Basic authentication provider."""

from __future__ import annotations

import base64
import binascii

from fastapi import Request

from app.auth.base import AuthResult
from app.core.config import Settings
from app.core.security import constant_time_equals

_CHALLENGE = 'Basic realm="Chokhix", charset="UTF-8"'


class BasicAuthProvider:
    """Validate ``Authorization: Basic <base64(user:pass)>`` credentials."""

    auth_type = "basic"

    def __init__(self, settings: Settings) -> None:
        self._username = settings.basic_username
        self._password = settings.basic_password

    async def authenticate(self, request: Request) -> AuthResult:
        header = request.headers.get("Authorization")
        if not header:
            return AuthResult(
                auth_type=self.auth_type,
                authenticated=False,
                present=False,
                error_code="MISSING_CREDENTIALS",
                error_message="No Authorization header was provided.",
                challenge=_CHALLENGE,
            )

        scheme, _, encoded = header.partition(" ")
        if scheme.lower() != "basic" or not encoded:
            return AuthResult(
                auth_type=self.auth_type,
                authenticated=False,
                present=True,
                error_code="MALFORMED_CREDENTIALS",
                error_message="Authorization header is not a valid Basic credential.",
                challenge=_CHALLENGE,
            )

        try:
            decoded = base64.b64decode(encoded.strip(), validate=True).decode("utf-8")
        except (binascii.Error, ValueError, UnicodeDecodeError):
            return AuthResult(
                auth_type=self.auth_type,
                authenticated=False,
                present=True,
                error_code="MALFORMED_CREDENTIALS",
                error_message="Basic credentials are not valid base64.",
                challenge=_CHALLENGE,
            )

        username, sep, password = decoded.partition(":")
        if not sep:
            return AuthResult(
                auth_type=self.auth_type,
                authenticated=False,
                present=True,
                error_code="MALFORMED_CREDENTIALS",
                error_message="Basic credentials must be in 'username:password' form.",
                challenge=_CHALLENGE,
            )

        user_ok = constant_time_equals(username, self._username)
        pass_ok = constant_time_equals(password, self._password)
        if user_ok and pass_ok:
            return AuthResult(
                auth_type=self.auth_type,
                authenticated=True,
                present=True,
                principal=username,
            )

        return AuthResult(
            auth_type=self.auth_type,
            authenticated=False,
            present=True,
            error_code="INVALID_CREDENTIALS",
            error_message="The provided username or password is incorrect.",
            challenge=_CHALLENGE,
        )
