"""Pydantic request/response models."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

from app.models import Link


class LinkCreate(BaseModel):
    """Request body for creating a short link."""

    target_url: HttpUrl = Field(..., description="The destination URL to shorten.")
    alias: str | None = Field(
        default=None,
        description="Optional custom short code (letters, digits, '-' and '_').",
    )
    expires_in_days: int | None = Field(
        default=None,
        ge=1,
        le=3650,
        description="Optional lifetime in days; omit for a link that never expires.",
    )


class LinkOut(BaseModel):
    """Public representation of a stored link."""

    model_config = ConfigDict(from_attributes=True)

    code: str
    target_url: str
    short_url: str
    created_at: datetime
    expires_at: datetime | None
    visits: int
    last_visited_at: datetime | None

    @classmethod
    def from_link(cls, link: Link, base_url: str) -> "LinkOut":
        return cls(
            code=link.code,
            target_url=link.target_url,
            short_url=f"{base_url.rstrip('/')}/{link.code}",
            created_at=link.created_at,
            expires_at=link.expires_at,
            visits=link.visits,
            last_visited_at=link.last_visited_at,
        )
