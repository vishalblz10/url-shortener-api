def test_root_and_health(client):
    assert client.get("/health").json() == {"status": "ok"}
    body = client.get("/").json()
    assert body["name"] == "URL Shortener API"


def test_create_link_returns_code_and_short_url(client):
    resp = client.post("/api/links", json={"target_url": "https://example.com/page"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["target_url"] == "https://example.com/page"
    assert data["code"]
    assert data["short_url"].endswith(data["code"])
    assert data["visits"] == 0
    assert data["expires_at"] is None


def test_create_link_with_custom_alias(client):
    resp = client.post(
        "/api/links",
        json={"target_url": "https://example.com/docs", "alias": "mylink"},
    )
    assert resp.status_code == 201
    assert resp.json()["code"] == "mylink"


def test_duplicate_alias_conflicts(client):
    payload = {"target_url": "https://example.com/", "alias": "dup"}
    assert client.post("/api/links", json=payload).status_code == 201
    second = client.post("/api/links", json=payload)
    assert second.status_code == 409


def test_invalid_alias_is_rejected(client):
    resp = client.post(
        "/api/links",
        json={"target_url": "https://example.com/", "alias": "bad alias!"},
    )
    assert resp.status_code == 422


def test_reserved_alias_is_rejected(client):
    resp = client.post(
        "/api/links",
        json={"target_url": "https://example.com/", "alias": "docs"},
    )
    assert resp.status_code == 422


def test_invalid_url_is_rejected(client):
    resp = client.post("/api/links", json={"target_url": "not-a-url"})
    assert resp.status_code == 422


def test_expires_in_days_sets_expiry(client):
    resp = client.post(
        "/api/links",
        json={"target_url": "https://example.com/", "expires_in_days": 7},
    )
    assert resp.status_code == 201
    assert resp.json()["expires_at"] is not None


def test_get_stats_and_missing_code(client):
    code = client.post("/api/links", json={"target_url": "https://example.com/a"}).json()["code"]
    assert client.get(f"/api/links/{code}").status_code == 200
    assert client.get("/api/links/does-not-exist").status_code == 404


def test_list_links_returns_created(client):
    for path in ("a", "b", "c"):
        client.post("/api/links", json={"target_url": f"https://example.com/{path}"})
    resp = client.get("/api/links")
    assert resp.status_code == 200
    assert len(resp.json()) == 3


def test_delete_link(client):
    code = client.post("/api/links", json={"target_url": "https://example.com/x"}).json()["code"]
    assert client.delete(f"/api/links/{code}").status_code == 204
    assert client.get(f"/api/links/{code}").status_code == 404
    # deleting again is a 404
    assert client.delete(f"/api/links/{code}").status_code == 404
