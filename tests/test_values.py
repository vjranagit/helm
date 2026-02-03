"""
Tests for values merging and parsing.
"""

import pytest

from helmpy.template.values import merge_values, parse_set_values


def test_merge_values_simple() -> None:
    """Test simple dictionary merging."""
    base = {"foo": "bar", "num": 1}
    override = {"foo": "baz", "new": "value"}

    result = merge_values(base, override)

    assert result == {"foo": "baz", "num": 1, "new": "value"}


def test_merge_values_nested() -> None:
    """Test nested dictionary merging."""
    base = {"config": {"host": "localhost", "port": 8080}}
    override = {"config": {"port": 9090, "tls": True}}

    result = merge_values(base, override)

    assert result == {"config": {"host": "localhost", "port": 9090, "tls": True}}


def test_parse_set_values_simple() -> None:
    """Test parsing simple --set values."""
    values = ["foo=bar", "num=42", "enabled=true"]

    result = parse_set_values(values)

    assert result == {"foo": "bar", "num": 42, "enabled": True}


def test_parse_set_values_nested() -> None:
    """Test parsing nested --set values."""
    values = ["config.host=localhost", "config.port=8080"]

    result = parse_set_values(values)

    assert result == {"config": {"host": "localhost", "port": 8080}}


def test_parse_set_values_array() -> None:
    """Test parsing array indices."""
    values = ["items[0]=first", "items[1]=second"]

    result = parse_set_values(values)

    assert result == {"items": ["first", "second"]}


def test_parse_set_values_invalid() -> None:
    """Test invalid --set format raises error."""
    with pytest.raises(ValueError, match="Invalid --set format"):
        parse_set_values(["invalid"])
