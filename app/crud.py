"""Database operations for links."""

from __future__ import annotations

from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Link, utcnow
from app.shortcode import generate_code

# How many times to retry random code generation on a collision before giving up.
_MAX_CODE_ATTEMPTS = 10


class AliasTaken(Exception):
    """Raised when a requested custom alias already exists."""


class CodeGenerationError(Exception):
    """Raised when a unique random code could not be generated."""


def get_link(db: Session, code: str) -> Link | None:
    return db.scalar(select(Link).where(Link.code == code))


def create_link(
    db: Session,
    target_url: str,
    alias: str | None = None,
    expires_in_days: int | None = None,
    code_length: int = 7,
) -> Link:
    """Create and persist a new link.

    Uses the supplied alias when given (raising AliasTaken on a duplicate),
    otherwise generates a unique random code.
    """
    expires_at = None
    if expires_in_days is not None:
        expires_at = utcnow() + timedelta(days=expires_in_days)

    if alias:
        if get_link(db, alias) is not None:
            raise AliasTaken(alias)
        code = alias
    else:
        code = _unique_code(db, code_length)

    link = Link(code=code, target_url=target_url, expires_at=expires_at)
    db.add(link)
    db.commit()
    db.refresh(link)
    return link


def _unique_code(db: Session, code_length: int) -> str:
    for _ in range(_MAX_CODE_ATTEMPTS):
        code = generate_code(code_length)
        if get_link(db, code) is None:
            return code
    raise CodeGenerationError("could not generate a unique code; try a longer code length")


def list_links(db: Session, limit: int = 50, offset: int = 0) -> list[Link]:
    stmt = select(Link).order_by(Link.created_at.desc()).limit(limit).offset(offset)
    return list(db.scalars(stmt))


def delete_link(db: Session, code: str) -> bool:
    link = get_link(db, code)
    if link is None:
        return False
    db.delete(link)
    db.commit()
    return True


def register_visit(db: Session, link: Link) -> None:
    link.visits += 1
    link.last_visited_at = utcnow()
    db.commit()


def is_expired(link: Link) -> bool:
    return link.expires_at is not None and link.expires_at <= utcnow()
