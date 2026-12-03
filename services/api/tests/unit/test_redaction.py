"""Unit tests for redaction rules."""

from __future__ import annotations

from app.core.redaction import REDACTED, redact_mapping


def test_core_credential_headers_always_redacted() -> None:
    result = redact_mapping(
        {
            "Authorization": "secret",
            "Proxy-Authorization": "secret",
            "Cookie": "secret",
            "Set-Cookie": "secret",
        }
    )
    assert all(v == REDACTED for v in result.values())


def test_pattern_based_redaction() -> None:
    result = redact_mapping(
        {
            "X-Api-Key": "k",
            "X-Session-Token": "t",
            "X-Secret-Thing": "s",
            "X-Normal": "n",
        }
    )
    assert result["X-Api-Key"] == REDACTED
    assert result["X-Session-Token"] == REDACTED
    assert result["X-Secret-Thing"] == REDACTED
    assert result["X-Normal"] == "n"


def test_keys_are_preserved() -> None:
    result = redact_mapping({"Authorization": "secret"})
    assert "Authorization" in result


def test_extra_patterns() -> None:
    result = redact_mapping({"X-Trace": "v"}, extra_patterns=("*trace*",))
    assert result["X-Trace"] == REDACTED
