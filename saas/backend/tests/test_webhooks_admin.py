from app.services import webhooks as webhook_svc


def test_webhook_subscription_lifecycle(auth_client):
    r = auth_client.get("/v1/webhook-subs/events")
    assert r.status_code == 200
    assert "post.published" in r.json()
    assert "*" in r.json()

    r = auth_client.post("/v1/webhook-subs/", json={
        "url": "https://example.invalid/hook",
        "events": ["post.published", "engagement.received"],
        "description": "ci",
    })
    assert r.status_code == 200, r.text
    body = r.json()
    sub_id = body["id"]
    assert body["secret"], "secret must be returned on create"

    r = auth_client.get("/v1/webhook-subs/")
    assert any(s["id"] == sub_id for s in r.json())
    # Secret must NOT be exposed on list
    for s in r.json():
        assert "secret" not in s

    r = auth_client.delete(f"/v1/webhook-subs/{sub_id}")
    assert r.status_code == 200


def test_webhook_unknown_event_rejected(auth_client):
    r = auth_client.post("/v1/webhook-subs/", json={
        "url": "https://example.invalid/h",
        "events": ["totally.fake"],
    })
    assert r.status_code == 400


def test_webhook_fire_and_deliver_signs_request(auth_client, db, monkeypatch):
    # Create sub via API (returns secret to verify against)
    r = auth_client.post("/v1/webhook-subs/", json={
        "url": "https://example.invalid/x",
        "events": ["post.published"],
    })
    sub_id = r.json()["id"]
    secret = r.json()["secret"]

    # Capture HTTP call & assert signature header
    captured = {}

    class _FakeResp:
        def __init__(self, status_code=200, text="ok"):
            self.status_code = status_code
            self.text = text

    class _FakeClient:
        def __init__(self, *a, **kw): pass
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def post(self, url, content=None, headers=None):
            captured["url"] = url
            captured["headers"] = headers
            captured["body"] = content
            return _FakeResp()

    import httpx
    monkeypatch.setattr(httpx, "Client", _FakeClient)

    # Fire event — runs inline since Celery isn't attached in tests.
    from app.workers import tasks
    monkeypatch.setattr(tasks.deliver_webhook, "delay", lambda *a, **k: None)
    n = webhook_svc.fire(org_id=1, event="post.published", data={"x": 1})
    assert n == 1

    # Delivery row was created; deliver it manually so the HTTP path runs.
    from app.models.webhooks import WebhookDelivery
    row = db.query(WebhookDelivery).filter_by(subscription_id=sub_id).first()
    assert row is not None
    webhook_svc.deliver_one(row.id)

    assert captured["url"] == "https://example.invalid/x"
    sig = captured["headers"]["X-Webhook-Signature"]
    assert sig.startswith("sha256=")
    # Verify HMAC matches stored secret
    import hashlib
    import hmac
    expected = hmac.new(secret.encode(), captured["body"], hashlib.sha256).hexdigest()
    assert sig == f"sha256={expected}"
    assert captured["headers"]["X-Webhook-Event"] == "post.published"
