import hashlib
import hmac

import httpx

from social_scheduler import APIError, SocialScheduler, verify_webhook


def test_verify_webhook_round_trip():
    secret = "topsecret"
    body = b'{"event":"post.published"}'
    sig = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    assert verify_webhook(body, sig, secret) is True


def test_verify_webhook_rejects_tampered():
    secret = "s"
    body = b'{"a":1}'
    sig = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    assert verify_webhook(b'{"a":2}', sig, secret) is False


def test_verify_webhook_rejects_missing():
    assert verify_webhook(b"x", None, "k") is False


class _FakeTransport(httpx.MockTransport):
    pass


def test_client_sets_authorization_and_parses_json():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["headers"] = dict(request.headers)
        captured["url"] = str(request.url)
        return httpx.Response(200, json={"id": 1, "body": "ok", "status": "scheduled"})

    sdk = SocialScheduler(base_url="https://api.example.com", token="sk_test")
    sdk._client = httpx.Client(transport=_FakeTransport(handler))

    out = sdk.posts.create(body="hi", targets=[{"account_id": 1}])
    assert out == {"id": 1, "body": "ok", "status": "scheduled"}
    assert captured["headers"]["authorization"] == "Bearer sk_test"
    assert captured["url"].endswith("/v1/posts/")


def test_client_raises_apierror_with_detail():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(403, json={"detail": "forbidden"})

    sdk = SocialScheduler(base_url="https://x", token=None)
    sdk._client = httpx.Client(transport=_FakeTransport(handler))

    try:
        sdk.posts.list()
    except APIError as e:
        assert e.status == 403
        assert e.detail == "forbidden"
    else:
        raise AssertionError("expected APIError")


def test_reports_analytics_pdf_returns_bytes():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=b"%PDF-1.4 ...", headers={"content-type": "application/pdf"})

    sdk = SocialScheduler(base_url="https://x", token="t")
    sdk._client = httpx.Client(transport=_FakeTransport(handler))

    data = sdk.reports.analytics_pdf(days=7)
    assert isinstance(data, bytes)
    assert data.startswith(b"%PDF-")


def test_context_manager_closes_client():
    sdk = SocialScheduler(base_url="https://x")
    with sdk as s:
        assert s is sdk
    # After __exit__ the underlying httpx client is closed.
    assert sdk._client.is_closed
