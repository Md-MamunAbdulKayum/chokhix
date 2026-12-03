"""Unit tests for security helpers."""

from __future__ import annotations

from app.core.security import constant_time_equals, new_request_id


def test_constant_time_equals_matches() -> None:
    assert constant_time_equals("abc", "abc") is True


def test_constant_time_equals_mismatch() -> None:
    assert constant_time_equals("abc", "abd") is False


def test_constant_time_equals_none() -> None:
    assert constant_time_equals(None, "abc") is False
    assert constant_time_equals("abc", None) is False


def test_new_request_id_is_prefixed_and_unique() -> None:
    a = new_request_id()
    b = new_request_id()
    assert a.startswith("req_")
    assert a != b
