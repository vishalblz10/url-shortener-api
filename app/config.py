"""Application settings, read from the environment with sensible defaults."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Runtime configuration for the API.

    Values are read from environment variables once at import time so the app
    can be configured without code changes (e.g. in a container).
    """

    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./data/links.db")
    base_url: str = os.getenv("BASE_URL", "http://localhost:8000")
    code_length: int = int(os.getenv("CODE_LENGTH", "7"))


settings = Settings()
