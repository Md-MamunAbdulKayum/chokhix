"""Authentication provider contract.

Every provider implements :class:`AuthProvider` and returns a normalized
:class:`AuthResult`. Providers must never log or echo credential values and
must not raise for ordinary invalid credentials.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

from fastapi import Request


@dataclass(slots=True)
class AuthResult:
    """Normalized outcome of an authentication attempt."""

    auth_type: str
    authenticated: bool
    # True when some credential material for this scheme was present, even if
    # it was malformed or invalid. Distinguishes "missing" from "wrong".
    present: bool = False
    error_code: str | None = None
    error_message: str | None = None
    principal: str | None = None
    scopes: list[str] | None = None
    # Optional ``WWW-Authenticate`` challenge value for 401 responses.
    challenge: str | None = None


@runtime_checkable
class AuthProvider(Protocol):
    """Contract implemented by every authentication provider."""

    #: Stable identifier, e.g. ``"basic"`` or ``"bearer"``.
    auth_type: str

    async def authenticate(self, request: Request) -> AuthResult:
        """Inspect ``request`` and return a normalized :class:`AuthResult`."""
        ...
