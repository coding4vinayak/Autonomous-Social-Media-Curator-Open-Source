"""Calendar reschedule (drag-and-drop) endpoint."""


def test_reschedule_moves_target(auth_client):
    # Connect an account + create a scheduled post
    r = auth_client.post("/v1/accounts/", json={
        "platform": "webhook", "handle": "cal-test",
        "credentials": {"url": "https://example.invalid/h"},
    })
    acct_id = r.json()["id"]

    r = auth_client.post("/v1/posts/", json={
        "body": "Calendar test",
        "targets": [{"account_id": acct_id, "scheduled_at": "2099-06-01T10:00:00"}],
    })
    assert r.status_code == 200
    post_id = r.json()["id"]

    # Fetch the calendar to get target ID
    r = auth_client.get("/v1/calendar/?start=2099-01-01T00:00:00&end=2099-12-31T23:59:59")
    assert r.status_code == 200
    entries = r.json()
    target = next(e for e in entries if e["post_id"] == post_id)
    target_id = target["id"]

    # Reschedule to a new time
    r = auth_client.patch(f"/v1/calendar/{target_id}", json={
        "scheduled_at": "2099-07-15T14:30:00",
    })
    assert r.status_code == 200, r.text
    assert r.json()["scheduled_at"].startswith("2099-07-15T14:30")
    assert r.json()["status"] == "scheduled"


def test_reschedule_rejects_published(auth_client, db):
    # Connect + create + manually mark as published
    r = auth_client.post("/v1/accounts/", json={
        "platform": "webhook", "handle": "cal-pub",
        "credentials": {"url": "https://example.invalid/h2"},
    })
    acct_id = r.json()["id"]
    r = auth_client.post("/v1/posts/", json={
        "body": "Already sent",
        "targets": [{"account_id": acct_id, "scheduled_at": "2099-01-01T00:00:00"}],
    })
    post_id = r.json()["id"]

    # Get target and mark published
    from app.models.post import PostTarget
    t = db.query(PostTarget).filter_by(post_id=post_id).first()
    t.status = "published"
    db.commit()

    r = auth_client.patch(f"/v1/calendar/{t.id}", json={
        "scheduled_at": "2099-08-01T00:00:00",
    })
    assert r.status_code == 400


def test_reschedule_not_found(auth_client):
    r = auth_client.patch("/v1/calendar/99999", json={
        "scheduled_at": "2099-01-01T00:00:00",
    })
    assert r.status_code == 404
