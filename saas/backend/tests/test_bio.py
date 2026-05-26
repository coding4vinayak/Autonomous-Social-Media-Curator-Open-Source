def test_bio_page_create_and_public_view(auth_client, client):
    r = auth_client.post("/v1/bio/", json={
        "slug": "acme", "title": "Acme Corp", "bio": "Hi", "theme": "light",
    })
    assert r.status_code == 200, r.text
    page_id = r.json()["id"]

    # Add a link
    r = auth_client.post(f"/v1/bio/{page_id}/links", json={
        "label": "Site", "url": "https://example.com", "position": 0,
    })
    assert r.status_code == 200, r.text

    # Public view (no auth)
    plain = client.__class__(client.app)  # fresh client, no Authorization header
    r = plain.get("/p/acme")
    assert r.status_code == 200
    body = r.json()
    assert body["title"] == "Acme Corp"
    assert len(body["links"]) == 1


def test_bio_invalid_slug(auth_client):
    r = auth_client.post("/v1/bio/", json={
        "slug": "Bad Slug!!", "title": "Nope",
    })
    assert r.status_code == 400


def test_bio_duplicate_slug(auth_client):
    r1 = auth_client.post("/v1/bio/", json={"slug": "uniq", "title": "A"})
    assert r1.status_code == 200
    r2 = auth_client.post("/v1/bio/", json={"slug": "uniq", "title": "B"})
    assert r2.status_code == 409
