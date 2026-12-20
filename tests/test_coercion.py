"""Tests for strict boolean coercion in config parsing."""

from __future__ import annotations


def test_coerce_bool_returns_default_for_none(coercion_api) -> None:
    assert coercion_api.coerce_bool(None, default=True, field_name="flag") is True


def test_as_bool_wrapper_forwards_default(parsing_api) -> None:

    assert parsing_api.as_bool(None, True, field_name="flag") is True


def test_coerce_bool_accepts_string_tokens(coercion_api) -> None:
    assert coercion_api.coerce_bool("true", default=False, field_name="flag") is True
    assert coercion_api.coerce_bool("0", default=True, field_name="flag") is False
