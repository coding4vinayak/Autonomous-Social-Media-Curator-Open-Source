"""Tests for AsyncSocialScheduler."""
import asyncio

import httpx
import pytest

from social_scheduler import APIError, AsyncSocialScheduler


class _FakeTransport(httpx.MockTransport):
    pass


def _make_handler(status=200, json_body=None, content=None):
    async def handler(request: httpx.Request) -> httpx.Response:
        if content is not None:
            return httpx.Response(status, content=content)
        return httpx.Response(status, json=json_body or {})
    return handler


@pytest.fixture()
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


def test_async_posts_create(event_loop):
    captured = {}

    async def handler(request: httpx.Request):
        captured["headers"] = dict(request.headers)
        captured["url"] = str(request.url)
        return httpx.Response(200, json={"id": 1, "body": "hi", "status": "scheduled"})

    async def run():
        sdk = AsyncSocialScheduler(base_url="https://api.example.com", token="sk_async")
        sdk._client = httpx.AsyncClient(transport=_FakeTransport(handler))
        result = await sdk.posts.create(body="hi", targets=[{"account_id": 1}])
        await sdk.close()
        return result

    result = event_loop.run_until_complete(run())
    assert result == {"id": 1, "body": "hi", "status": "scheduled"}
    assert captured["headers"]["authorization"] == "Bearer sk_async"
    assert captured["url"].endswith("/v1/posts/")


def test_async_raises_apierror(event_loop):
    async def handler(request: httpx.Request):
        return httpx.Response(403, json={"detail": "nope"})

    async def run():
        sdk = AsyncSocialScheduler(base_url="https://x", token="t")
        sdk._client = httpx.AsyncClient(transport=_FakeTransport(handler))
        try:
            await sdk.posts.list()
        except APIError as e:
            return e
        finally:
            await sdk.close()
        return None

    err = event_loop.run_until_complete(run())
    assert err is not None
    assert err.status == 403
    assert err.detail == "nope"


def test_async_context_manager(event_loop):
    async def run():
        sdk = AsyncSocialScheduler(base_url="https://x")
        async with sdk as s:
            assert s is sdk
        return sdk

    sdk = event_loop.run_until_complete(run())
    assert sdk._client.is_closed


def test_async_reports_pdf(event_loop):
    async def handler(request: httpx.Request):
        return httpx.Response(200, content=b"%PDF-1.4 fake")

    async def run():
        sdk = AsyncSocialScheduler(base_url="https://x", token="t")
        sdk._client = httpx.AsyncClient(transport=_FakeTransport(handler))
        data = await sdk.reports.analytics_pdf(7)
        await sdk.close()
        return data

    result = event_loop.run_until_complete(run())
    assert isinstance(result, bytes)
    assert result.startswith(b"%PDF-")
