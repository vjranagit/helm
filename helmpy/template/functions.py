"""
Template functions library - Helm-compatible template functions.
"""

import base64
import hashlib
import json
import re
from typing import Any


def default(value: Any, default_value: Any) -> Any:
    """
    Return default value if value is None or empty string.

    Args:
        value: Input value
        default_value: Default to return if value is None/empty

    Returns:
        value or default_value
    """
    if value is None or value == "":
        return default_value
    return value


def required(message: str, value: Any) -> Any:
    """
    Require a value to be set, raise error if not.

    Args:
        message: Error message if value is missing
        value: Value to check

    Returns:
        value if set

    Raises:
        ValueError: If value is None or empty
    """
    if value is None or value == "":
        raise ValueError(f"Required value missing: {message}")
    return value


def quote(value: Any) -> str:
    """
    Quote a string value.

    Args:
        value: Value to quote

    Returns:
        Quoted string
    """
    return f'"{value}"'


def squote(value: Any) -> str:
    """
    Single-quote a string value.

    Args:
        value: Value to quote

    Returns:
        Single-quoted string
    """
    return f"'{value}'"


def b64enc(value: str) -> str:
    """
    Base64 encode a string.

    Args:
        value: String to encode

    Returns:
        Base64 encoded string
    """
    return base64.b64encode(value.encode()).decode()


def b64dec(value: str) -> str:
    """
    Base64 decode a string.

    Args:
        value: Base64 string to decode

    Returns:
        Decoded string
    """
    return base64.b64decode(value.encode()).decode()


def sha256sum(value: str) -> str:
    """
    Calculate SHA256 hash of a string.

    Args:
        value: String to hash

    Returns:
        SHA256 hex digest
    """
    return hashlib.sha256(value.encode()).hexdigest()


def to_json(value: Any) -> str:
    """
    Convert value to JSON string.

    Args:
        value: Value to convert

    Returns:
        JSON string
    """
    return json.dumps(value)


def from_json(value: str) -> Any:
    """
    Parse JSON string to Python object.

    Args:
        value: JSON string

    Returns:
        Parsed object
    """
    return json.loads(value)


def to_yaml(value: Any) -> str:
    """
    Convert value to YAML string.

    Args:
        value: Value to convert

    Returns:
        YAML string
    """
    import yaml

    return yaml.dump(value, default_flow_style=False)


def to_toml(value: Any) -> str:
    """
    Convert value to TOML string.

    Args:
        value: Value to convert (dict)

    Returns:
        TOML string
    """
    try:
        import tomli_w

        return tomli_w.dumps(value)
    except ImportError:
        # Fallback if tomli_w not available
        raise RuntimeError("toToml requires tomli_w package: pip install tomli-w")


def upper(value: str) -> str:
    """
    Convert string to uppercase.

    Args:
        value: String to convert

    Returns:
        Uppercase string
    """
    return value.upper()


def lower(value: str) -> str:
    """
    Convert string to lowercase.

    Args:
        value: String to convert

    Returns:
        Lowercase string
    """
    return value.lower()


def title(value: str) -> str:
    """
    Convert string to title case.

    Args:
        value: String to convert

    Returns:
        Title cased string
    """
    return value.title()


def trim(value: str) -> str:
    """
    Trim whitespace from string.

    Args:
        value: String to trim

    Returns:
        Trimmed string
    """
    return value.strip()


def trimPrefix(prefix: str, value: str) -> str:
    """
    Remove prefix from string if present.

    Args:
        prefix: Prefix to remove
        value: String to process

    Returns:
        String with prefix removed
    """
    if value.startswith(prefix):
        return value[len(prefix) :]
    return value


def trimSuffix(suffix: str, value: str) -> str:
    """
    Remove suffix from string if present.

    Args:
        suffix: Suffix to remove
        value: String to process

    Returns:
        String with suffix removed
    """
    if value.endswith(suffix):
        return value[: -len(suffix)]
    return value


def indent(spaces: int, value: str) -> str:
    """
    Indent all lines of a string.

    Args:
        spaces: Number of spaces to indent
        value: String to indent

    Returns:
        Indented string
    """
    prefix = " " * spaces
    lines = value.splitlines(keepends=True)
    return "".join(prefix + line for line in lines)


def nindent(spaces: int, value: str) -> str:
    """
    Indent all lines and add newline at start.

    Args:
        spaces: Number of spaces to indent
        value: String to indent

    Returns:
        Indented string with leading newline
    """
    return "\n" + indent(spaces, value)


def replace(old: str, new: str, value: str) -> str:
    """
    Replace all occurrences of old with new in string.

    Args:
        old: String to replace
        new: Replacement string
        value: String to process

    Returns:
        String with replacements
    """
    return value.replace(old, new)


def contains(substr: str, value: str) -> bool:
    """
    Check if string contains substring.

    Args:
        substr: Substring to find
        value: String to search

    Returns:
        True if substring found
    """
    return substr in value


def has_prefix(prefix: str, value: str) -> bool:
    """
    Check if string has prefix.

    Args:
        prefix: Prefix to check
        value: String to check

    Returns:
        True if has prefix
    """
    return value.startswith(prefix)


def has_suffix(suffix: str, value: str) -> bool:
    """
    Check if string has suffix.

    Args:
        suffix: Suffix to check
        value: String to check

    Returns:
        True if has suffix
    """
    return value.endswith(suffix)


def kebabcase(value: str) -> str:
    """
    Convert string to kebab-case.

    Args:
        value: String to convert

    Returns:
        kebab-cased string
    """
    # Replace spaces and underscores with hyphens
    value = re.sub(r"[\s_]+", "-", value)
    # Insert hyphen before uppercase letters and convert to lowercase
    value = re.sub(r"([a-z])([A-Z])", r"\1-\2", value).lower()
    return value


def snakecase(value: str) -> str:
    """
    Convert string to snake_case.

    Args:
        value: String to convert

    Returns:
        snake_cased string
    """
    # Replace spaces and hyphens with underscores
    value = re.sub(r"[\s-]+", "_", value)
    # Insert underscore before uppercase letters and convert to lowercase
    value = re.sub(r"([a-z])([A-Z])", r"\1_\2", value).lower()
    return value


def camelcase(value: str) -> str:
    """
    Convert string to camelCase.

    Args:
        value: String to convert

    Returns:
        camelCased string
    """
    parts = re.split(r"[\s\-_]+", value)
    if not parts:
        return value

    return parts[0].lower() + "".join(word.capitalize() for word in parts[1:])


def list_func(*items: Any) -> list[Any]:
    """
    Create a list from items.

    Args:
        *items: Items to put in list

    Returns:
        List of items
    """
    return list(items)


def dict_func(**kwargs: Any) -> dict[str, Any]:
    """
    Create a dictionary from keyword arguments.

    Args:
        **kwargs: Key-value pairs

    Returns:
        Dictionary
    """
    return kwargs


def empty(value: Any) -> bool:
    """
    Check if value is empty.

    Args:
        value: Value to check

    Returns:
        True if empty/None
    """
    if value is None:
        return True
    if isinstance(value, (str, list, dict)):
        return len(value) == 0
    return False


def coalesce(*values: Any) -> Any:
    """
    Return first non-empty value.

    Args:
        *values: Values to check

    Returns:
        First non-empty value or None
    """
    for val in values:
        if not empty(val):
            return val
    return None


def ternary(true_val: Any, false_val: Any, condition: bool) -> Any:
    """
    Ternary operator: return true_val if condition else false_val.

    Args:
        true_val: Value to return if condition is true
        false_val: Value to return if condition is false
        condition: Condition to evaluate

    Returns:
        true_val or false_val
    """
    return true_val if condition else false_val


# Template function registry
TEMPLATE_FUNCTIONS = {
    "default": default,
    "required": required,
    "quote": quote,
    "squote": squote,
    "b64enc": b64enc,
    "b64dec": b64dec,
    "sha256sum": sha256sum,
    "toJson": to_json,
    "fromJson": from_json,
    "toYaml": to_yaml,
    "toToml": to_toml,
    "upper": upper,
    "lower": lower,
    "title": title,
    "trim": trim,
    "trimPrefix": trimPrefix,
    "trimSuffix": trimSuffix,
    "indent": indent,
    "nindent": nindent,
    "replace": replace,
    "contains": contains,
    "hasPrefix": has_prefix,
    "hasSuffix": has_suffix,
    "kebabcase": kebabcase,
    "snakecase": snakecase,
    "camelcase": camelcase,
    "list": list_func,
    "dict": dict_func,
    "empty": empty,
    "coalesce": coalesce,
    "ternary": ternary,
}
