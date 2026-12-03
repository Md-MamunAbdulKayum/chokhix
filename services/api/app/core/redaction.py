"""Redaction of sensitive request data.

Values are redacted *before* they are recorded or logged. Core credential
fields can never be disabled in the default safe mode; users may only add extra
patterns on top of the built-in ones.
"""

from __future__ import annotations

import fnmatch

REDACTED = "[REDACTED]"

# Header names that are always redacted (case-insensitive, exact match).
_ALWAYS_REDACT_HEADERS: frozenset[str] = frozenset(
    {
        "authorization",
        "proxy-authorization",
        "cookie",
        "set-cookie",
    }
)

# Glob patterns applied to header and query-parameter names (case-insensitive).
_SENSITIVE_NAME_PATTERNS: tuple[str, ...] = (
    "*token*",
    "*secret*",
    "*password*",
    "*passwd*",
    "*api-key*",
    "*apikey*",
    "*key*",
    "*auth*",
)


def _name_is_sensitive(name: str, extra_patterns: tuple[str, ...]) -> bool:
    lowered = name.lower()
    if lowered in _ALWAYS_REDACT_HEADERS:
        return True
    for pattern in _SENSITIVE_NAME_PATTERNS + extra_patterns:
        if fnmatch.fnmatch(lowered, pattern.lower()):
            return True
    return False


def redact_mapping(
    values: dict[str, str],
    *,
    extra_patterns: tuple[str, ...] = (),
) -> dict[str, str]:
    """Return a copy of ``values`` with sensitive values replaced.

    Keys are preserved so that it is still visible *which* header or parameter
    was sent; only the value is replaced with :data:`REDACTED`.
    """

    redacted: dict[str, str] = {}
    for key, value in values.items():
        if _name_is_sensitive(key, extra_patterns):
            redacted[key] = REDACTED
        else:
            redacted[key] = value
    return redacted
