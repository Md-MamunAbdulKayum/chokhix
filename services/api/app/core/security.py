"""Security helpers.

Centralizes constant-time secret comparison and request-id generation so the
same safe primitives are used across all auth providers.
"""

from __future__ import annotations

import secrets
import uuid


def constant_time_equals(provided: str | None, expected: str | None) -> bool:
    """Compare two strings in constant time.

    Returns ``False`` if either value is ``None``. Uses
    :func:`secrets.compare_digest` to avoid leaking length/content via timing.
    """

    if provided is None or expected is None:
        return False
    return secrets.compare_digest(provided.encode("utf-8"), expected.encode("utf-8"))


def new_request_id() -> str:
    """Generate a unique, prefixed request identifier."""

    return f"req_{uuid.uuid4().hex}"
