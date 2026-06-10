from datetime import timedelta

from sqlalchemy import select

from app import crud
from app.models import Link, utcnow


def test_redirect_follows_to_target_and_counts_visits(client):
    code = client.post(
        "/api/links", json={"target_url": "https://example.com/page"}
    ).json()["code"]

    resp = client.get(f"/{code}", follow_redirects=False)
    assert resp.status_code == 307
    assert resp.headers["location"] == "https://example.com/page"

    # the visit was recorded
    stats = client.get(f"/api/links/{code}").json()
    assert stats["visits"] == 1
    assert stats["last_visited_at"] is not None


def test_unknown_code_returns_404(client):
    assert client.get("/nope404", follow_redirects=False).status_code == 404


def test_expired_link_returns_410(client, db):
    code = client.post(
        "/api/links", json={"target_url": "https://example.com/page"}
    ).json()["code"]

    link = db.scalar(select(Link).where(Link.code == code))
    link.expires_at = utcnow() - timedelta(days=1)
    db.commit()

    assert client.get(f"/{code}", follow_redirects=False).status_code == 410


def test_is_expired_helper():
    assert crud.is_expired(Link(expires_at=utcnow() - timedelta(seconds=1)))
    assert not crud.is_expired(Link(expires_at=utcnow() + timedelta(days=1)))
    assert not crud.is_expired(Link(expires_at=None))
