"""Short-code generation and custom-alias validation."""

from __future__ import annotations

import re
import secrets
import string

# Base62 alphabet keeps codes short and URL-safe.
ALPHABET = string.ascii_letters + string.digits

# A custom alias may use letters, digits, hyphen and underscore.
_ALIAS_RE = re.compile(r"^[A-Za-z0-9_-]{1,32}$")

# Aliases that would collide with real routes are not allowed.
RESERVED_ALIASES = frozenset({"api", "health", "docs", "redoc", "openapi.json"})


def generate_code(length: int = 7) -> str:
    """Return a random base62 code of the requested length."""
    if length < 1:
        raise ValueError("length must be >= 1")
    return "".join(secrets.choice(ALPHABET) for _ in range(length))


def is_valid_alias(alias: str) -> bool:
    """True if the alias matches the allowed character set and length."""
    return bool(_ALIAS_RE.fullmatch(alias))


def is_reserved_alias(alias: str) -> bool:
    """True if the alias would shadow a built-in route."""
    return alias.lower() in RESERVED_ALIASES
