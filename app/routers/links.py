"""CRUD endpoints for managing short links under /api/links."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app import crud
from app.config import settings
from app.database import get_db
from app.schemas import LinkCreate, LinkOut
from app.shortcode import is_reserved_alias, is_valid_alias

router = APIRouter(prefix="/api/links", tags=["links"])


@router.post("", response_model=LinkOut, status_code=status.HTTP_201_CREATED)
def create_link(payload: LinkCreate, db: Session = Depends(get_db)) -> LinkOut:
    alias = payload.alias
    if alias is not None:
        if not is_valid_alias(alias):
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_ENTITY,
                "alias may contain only letters, digits, '-' and '_' (1-32 chars)",
            )
        if is_reserved_alias(alias):
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_ENTITY,
                f"alias '{alias}' is reserved",
            )

    try:
        link = crud.create_link(
            db,
            target_url=str(payload.target_url),
            alias=alias,
            expires_in_days=payload.expires_in_days,
            code_length=settings.code_length,
        )
    except crud.AliasTaken:
        raise HTTPException(status.HTTP_409_CONFLICT, f"alias '{alias}' is already in use")
    except crud.CodeGenerationError as exc:  # pragma: no cover - defensive
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, str(exc))

    return LinkOut.from_link(link, settings.base_url)


@router.get("", response_model=list[LinkOut])
def list_links(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
) -> list[LinkOut]:
    links = crud.list_links(db, limit=limit, offset=offset)
    return [LinkOut.from_link(link, settings.base_url) for link in links]


@router.get("/{code}", response_model=LinkOut)
def get_link(code: str, db: Session = Depends(get_db)) -> LinkOut:
    link = crud.get_link(db, code)
    if link is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "short link not found")
    return LinkOut.from_link(link, settings.base_url)


@router.delete("/{code}", status_code=status.HTTP_204_NO_CONTENT)
def delete_link(code: str, db: Session = Depends(get_db)) -> None:
    if not crud.delete_link(db, code):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "short link not found")
