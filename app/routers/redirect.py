"""Public redirect endpoint: GET /{code} -> the original URL."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db

router = APIRouter(tags=["redirect"])


@router.get("/{code}", include_in_schema=False)
def follow(code: str, db: Session = Depends(get_db)) -> RedirectResponse:
    link = crud.get_link(db, code)
    if link is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "short link not found")
    if crud.is_expired(link):
        raise HTTPException(status.HTTP_410_GONE, "short link has expired")

    crud.register_visit(db, link)
    return RedirectResponse(url=link.target_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)
