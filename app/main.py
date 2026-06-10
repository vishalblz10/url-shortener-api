"""FastAPI application wiring."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import __version__
from app.database import init_db
from app.routers import links, redirect


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="URL Shortener API",
    description=(
        "Create short links with optional custom aliases and expiry, "
        "then follow them via a redirect that records click analytics."
    ),
    version=__version__,
    lifespan=lifespan,
)


@app.get("/", tags=["meta"])
def root() -> dict:
    return {"name": "URL Shortener API", "version": __version__, "docs": "/docs", "health": "/health"}


@app.get("/health", tags=["meta"])
def health() -> dict:
    return {"status": "ok"}


# The links router is registered before the catch-all redirect route so that
# /api/... and the meta routes always take precedence over /{code}.
app.include_router(links.router)
app.include_router(redirect.router)
