"""ORM models."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def utcnow() -> datetime:
    """Naive UTC timestamp.

    Stored values are naive (no tzinfo) so comparisons against other naive
    UTC values stay consistent across SQLite, which does not persist offsets.
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Link(Base):
    """A single short link and its click statistics."""

    __tablename__ = "links"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    target_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime, default=None)
    visits: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_visited_at: Mapped[datetime | None] = mapped_column(DateTime, default=None)

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"<Link code={self.code!r} visits={self.visits}>"
