def test_supported_platforms(auth_client):
    r = auth_client.get("/v1/accounts/platforms")
    assert r.status_code == 200
    keys = {p["key"] for p in r.json()}
    assert {"twitter", "linkedin", "facebook", "mastodon", "bluesky", "webhook"} <= keys


def test_connect_account_and_create_post(auth_client):
    r = auth_client.post("/v1/accounts/", json={
        "platform": "webhook", "handle": "test-hook",
        "credentials": {"url": "https://example.invalid/hook"},
    })
    assert r.status_code == 200, r.text
    acct_id = r.json()["id"]

    r = auth_client.post("/v1/posts/", json={
        "body": "Hello world",
        "targets": [{"account_id": acct_id, "scheduled_at": "2099-01-01T00:00:00"}],
    })
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "scheduled"

    r = auth_client.get("/v1/posts/")
    assert r.status_code == 200 and len(r.json()) == 1


def test_unknown_platform_rejected(auth_client):
    r = auth_client.post("/v1/accounts/", json={
        "platform": "myspace", "handle": "x", "credentials": {},
    })
    assert r.status_code == 400


def test_post_requires_target(auth_client):
    r = auth_client.post("/v1/posts/", json={"body": "x", "targets": []})
    assert r.status_code == 400
