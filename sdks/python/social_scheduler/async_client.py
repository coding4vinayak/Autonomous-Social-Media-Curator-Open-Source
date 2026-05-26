"""Async Python client for the Social Scheduler API (httpx.AsyncClient)."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Iterable

import httpx

from .client import APIError, Platform, WebhookEvent


class _AsyncSection:
    def __init__(self, c: AsyncSocialScheduler) -> None:
        self._c = c


class AsyncSocialScheduler:
    """Async counterpart of SocialScheduler. Use with `async with`."""

    def __init__(self, *, base_url: str, token: str | None = None, timeout: float = 30.0) -> None:
        self.base_url = base_url.rstrip("/")
        self._token = token
        self._client = httpx.AsyncClient(timeout=timeout)

        self.auth = AsyncAuthAPI(self)
        self.accounts = AsyncAccountsAPI(self)
        self.posts = AsyncPostsAPI(self)
        self.calendar = AsyncCalendarAPI(self)
        self.analytics = AsyncAnalyticsAPI(self)
        self.webhooks = AsyncWebhooksAPI(self)
        self.ai = AsyncAIAPI(self)
        self.reports = AsyncReportsAPI(self)

    def set_token(self, token: str | None) -> None:
        self._token = token

    async def close(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> AsyncSocialScheduler:
        return self

    async def __aexit__(self, *exc: Any) -> None:
        await self.close()

    async def _request(
        self,
        method: str,
        path: str,
        *,
        json: Any | None = None,
        params: dict[str, Any] | None = None,
        raw: bool = False,
    ) -> Any:
        headers: dict[str, str] = {"Content-Type": "application/json"}
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        r = await self._client.request(
            method, f"{self.base_url}/v1{path}",
            json=json, params=params, headers=headers,
        )
        if r.status_code >= 400:
            try:
                detail = r.json().get("detail", r.text)
            except Exception:  # noqa: BLE001
                detail = r.text
            raise APIError(r.status_code, detail)
        if raw:
            return r.content
        if r.status_code == 204 or not r.content:
            return None
        return r.json()


class AsyncAuthAPI(_AsyncSection):
    async def signup(self, *, email: str, password: str, org_name: str) -> dict:
        return await self._c._request("POST", "/auth/signup", json={"email": email, "password": password, "org_name": org_name})

    async def login(self, *, email: str, password: str) -> dict:
        return await self._c._request("POST", "/auth/login", json={"email": email, "password": password})

    async def me(self) -> dict:
        return await self._c._request("GET", "/auth/me")

    async def forgot_password(self, email: str) -> dict:
        return await self._c._request("POST", "/auth/forgot-password", json={"email": email})

    async def reset_password(self, token: str, password: str) -> dict:
        return await self._c._request("POST", "/auth/reset-password", json={"token": token, "password": password})


class AsyncAccountsAPI(_AsyncSection):
    async def list(self) -> list[dict]:
        return await self._c._request("GET", "/accounts/")

    async def platforms(self) -> list[dict]:
        return await self._c._request("GET", "/accounts/platforms")

    async def connect(self, *, platform: Platform, handle: str, credentials: dict) -> dict:
        return await self._c._request("POST", "/accounts/", json={"platform": platform, "handle": handle, "credentials": credentials})

    async def disconnect(self, account_id: int) -> dict:
        return await self._c._request("DELETE", f"/accounts/{account_id}")


class AsyncPostsAPI(_AsyncSection):
    async def list(self, status: str | None = None) -> list[dict]:
        return await self._c._request("GET", "/posts/", params={"status": status} if status else None)

    async def create(
        self,
        *,
        body: str,
        targets: Iterable[dict],
        category: str = "",
        tags: list[str] | None = None,
        require_approval: bool = False,
    ) -> dict:
        return await self._c._request(
            "POST", "/posts/",
            json={
                "body": body, "targets": list(targets),
                "category": category, "tags": tags or [],
                "require_approval": require_approval,
            },
        )

    async def delete(self, post_id: int) -> dict:
        return await self._c._request("DELETE", f"/posts/{post_id}")


class AsyncCalendarAPI(_AsyncSection):
    async def feed(self, start: datetime, end: datetime) -> list[dict]:
        return await self._c._request(
            "GET", "/calendar/",
            params={"start": start.isoformat(), "end": end.isoformat()},
        )


class AsyncAnalyticsAPI(_AsyncSection):
    async def summary(self, days: int = 30) -> list[dict]:
        return await self._c._request("GET", "/analytics/summary", params={"days": days})


class AsyncWebhooksAPI(_AsyncSection):
    async def events(self) -> list[str]:
        return await self._c._request("GET", "/webhook-subs/events")

    async def list(self) -> list[dict]:
        return await self._c._request("GET", "/webhook-subs/")

    async def create(self, *, url: str, events: list[WebhookEvent] | None = None, description: str = "") -> dict:
        return await self._c._request(
            "POST", "/webhook-subs/",
            json={"url": url, "events": events or ["*"], "description": description},
        )

    async def delete(self, sub_id: int) -> dict:
        return await self._c._request("DELETE", f"/webhook-subs/{sub_id}")

    async def deliveries(self, sub_id: int) -> list[dict]:
        return await self._c._request("GET", f"/webhook-subs/{sub_id}/deliveries")


class AsyncAIAPI(_AsyncSection):
    async def caption(self, *, topic: str, platform: Platform = "twitter", tone: str = "friendly", audience: str = "professionals") -> dict:
        return await self._c._request("POST", "/ai/caption", json={"topic": topic, "platform": platform, "tone": tone, "audience": audience})

    async def rewrite(self, body: str, platform: Platform) -> dict:
        return await self._c._request("POST", "/ai/rewrite", json={"body": body, "platform": platform})

    async def hashtags(self, body: str, platform: Platform = "twitter", limit: int = 5) -> dict:
        return await self._c._request("POST", "/ai/hashtags", json={"body": body, "platform": platform, "limit": limit})


class AsyncReportsAPI(_AsyncSection):
    async def analytics_pdf(self, days: int = 30) -> bytes:
        return await self._c._request("GET", "/reports/analytics.pdf", params={"days": days}, raw=True)
