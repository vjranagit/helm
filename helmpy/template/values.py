"""
Values merging and parsing functionality.
"""

from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml


def merge_values(*value_dicts: dict[str, Any]) -> dict[str, Any]:
    """
    Merge multiple value dictionaries with deep merging.

    Later dictionaries override earlier ones. Nested dictionaries
    are merged recursively.

    Args:
        *value_dicts: Variable number of value dictionaries

    Returns:
        Merged dictionary
    """
    if not value_dicts:
        return {}

    result = deepcopy(value_dicts[0])

    for values in value_dicts[1:]:
        result = _deep_merge(result, values)

    return result


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """
    Deep merge two dictionaries.

    Args:
        base: Base dictionary
        override: Override dictionary

    Returns:
        Merged dictionary
    """
    result = deepcopy(base)

    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = deepcopy(value)

    return result


def parse_set_values(set_values: list[str] | tuple[str, ...]) -> dict[str, Any]:
    """
    Parse --set style values into dictionary.

    Supports:
    - Simple values: foo=bar
    - Nested values: foo.bar=baz
    - Array indices: foo[0]=bar

    Args:
        set_values: List of key=value strings

    Returns:
        Parsed values dictionary
    """
    result: dict[str, Any] = {}

    for item in set_values:
        if "=" not in item:
            raise ValueError(f"Invalid --set format: {item} (expected key=value)")

        key, value = item.split("=", 1)
        _set_nested_value(result, key, value)

    return result


def _set_nested_value(target: dict[str, Any], key: str, value: str) -> None:
    """
    Set a nested value in a dictionary using dot notation.

    Args:
        target: Target dictionary
        key: Dot-separated key path
        value: Value to set
    """
    parts = key.split(".")
    current = target

    for part in parts[:-1]:
        # Handle array indices
        if "[" in part and "]" in part:
            array_name, index_str = part.split("[")
            index = int(index_str.rstrip("]"))

            if array_name not in current:
                current[array_name] = []
            if not isinstance(current[array_name], list):
                current[array_name] = []

            # Extend list if needed
            while len(current[array_name]) <= index:
                current[array_name].append({})

            current = current[array_name][index]
        else:
            if part not in current:
                current[part] = {}
            if not isinstance(current[part], dict):
                current[part] = {}
            current = current[part]

    # Set final value
    final_key = parts[-1]
    if "[" in final_key and "]" in final_key:
        array_name, index_str = final_key.split("[")
        index = int(index_str.rstrip("]"))

        if array_name not in current:
            current[array_name] = []
        if not isinstance(current[array_name], list):
            current[array_name] = []

        while len(current[array_name]) <= index:
            current[array_name].append(None)

        current[array_name][index] = _parse_value(value)
    else:
        current[final_key] = _parse_value(value)


def _parse_value(value: str) -> Any:
    """
    Parse a string value into appropriate Python type.

    Args:
        value: String value

    Returns:
        Parsed value (str, int, float, bool, or original string)
    """
    # Try boolean
    if value.lower() in ("true", "false"):
        return value.lower() == "true"

    # Try integer
    try:
        return int(value)
    except ValueError:
        pass

    # Try float
    try:
        return float(value)
    except ValueError:
        pass

    # Return as string
    return value


def load_values_file(path: str | Path) -> dict[str, Any]:
    """
    Load values from YAML file.

    Args:
        path: Path to values file

    Returns:
        Values dictionary
    """
    with open(path, "r", encoding="utf-8") as f:
        values = yaml.safe_load(f)
        return values or {}
