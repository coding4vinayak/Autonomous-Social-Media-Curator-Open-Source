"""Synchronous Python client for the Social Scheduler API."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Iterable, Literal

import httpx

Platform = Literal[
    "twitter", "linkedin", "facebook", "instagram", "threads", "tiktok",
    "youtube", "pinterest", "reddit", "mastodon", "bluesky", "discord",
    "slack", "telegram", "webhook",
]
WebhookEvent = Literal[
    "post.published", "post.failed", "post.scheduled",
    "engagement.received", "approval.requested", "approval.decided", "*",
]


class APIError(Exception):
    """Non-2xx response from the API."""

    def __init__(self, status: int, detail: str) -> None:
        super().__init__(f"{status}: {detail}")
        self.status = status
        self.detail = detail


class _Section:
    def __init__(self, c: SocialScheduler) -> None:
        self._c = c


class SocialScheduler:
    """Top-level client. All resource APIs are exposed as attributes."""

    def __init__(self, *, base_url: str, token: str | None = None, timeout: float = 30.0) -> None:
        self.base_url = base_url.rstrip("/")
        self._token = token
        self._client = httpx.Client(timeout=timeout)

        self.auth = AuthAPI(self)
        self.accounts = AccountsAPI(self)
        self.posts = PostsAPI(self)
        self.calendar = CalendarAPI(self)
        self.analytics = AnalyticsAPI(self)
        self.webhooks = WebhooksAPI(self)
        self.ai = AIAPI(self)
        self.reports = ReportsAPI(self)

    # ---- low-level ----
    def set_token(self, token: str | None) -> None:
        self._token = token

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> SocialScheduler:
        return self

    def __exit__(self, *exc: Any) -> None:
        self.close()

    def _request(
        self,
        method: str,
        path: str,
        *,
        json: Any | None = None,
        params: dict[str, Any] | None = None,
        raw: bool = False,
    ) -> Any:
        headers = {"Content-Type": "application/json"}
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        r = self._client.request(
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


class AuthAPI(_Section):
    def signup(self, *, email: str, password: str, org_name: str) -> dict:
        return self._c._request("POST", "/auth/signup", json=locals_to_payload(email=email, password=password, org_name=org_name))

    def login(self, *, email: str, password: str) -> dict:
        return self._c._request("POST", "/auth/login", json={"email": email, "password": password})

    def me(self) -> dict:
        return self._c._request("GET", "/auth/me")

    def forgot_password(self, email: str) -> dict:
        return self._c._request("POST", "/auth/forgot-password", json={"email": email})

    def reset_password(self, token: str, password: str) -> dict:
        return self._c._request("POST", "/auth/reset-password", json={"token": token, "password": password})


class AccountsAPI(_Section):
    def list(self) -> list[dict]:
        return self._c._request("GET", "/accounts/")

    def platforms(self) -> list[dict]:
        return self._c._request("GET", "/accounts/platforms")

    def connect(self, *, platform: Platform, handle: str, credentials: dict) -> dict:
        return self._c._request("POST", "/accounts/", json={"platform": platform, "handle": handle, "credentials": credentials})

    def disconnect(self, account_id: int) -> dict:
        return self._c._request("DELETE", f"/accounts/{account_id}")


class PostsAPI(_Section):
    def list(self, status: str | None = None) -> list[dict]:
        return self._c._request("GET", "/posts/", params={"status": status} if status else None)

    def create(
        self,
        *,
        body: str,
        targets: Iterable[dict],
        category: str = "",
        tags: list[str] | None = None,
        require_approval: bool = False,
    ) -> dict:
        return self._c._request(
            "POST", "/posts/",
            json={
                "body": body, "targets": list(targets),
                "category": category, "tags": tags or [],
                "require_approval": require_approval,
            },
        )

    def delete(self, post_id: int) -> dict:
        return self._c._request("DELETE", f"/posts/{post_id}")


class CalendarAPI(_Section):
    def feed(self, start: datetime, end: datetime) -> list[dict]:
        return self._c._request(
            "GET", "/calendar/",
            params={"start": start.isoformat(), "end": end.isoformat()},
        )


class AnalyticsAPI(_Section):
    def summary(self, days: int = 30) -> list[dict]:
        return self._c._request("GET", "/analytics/summary", params={"days": days})


class WebhooksAPI(_Section):
    def events(self) -> list[str]:
        return self._c._request("GET", "/webhook-subs/events")

    def list(self) -> list[dict]:
        return self._c._request("GET", "/webhook-subs/")

    def create(self, *, url: str, events: list[WebhookEvent] | None = None, description: str = "") -> dict:
        return self._c._request(
            "POST", "/webhook-subs/",
            json={"url": url, "events": events or ["*"], "description": description},
        )

    def delete(self, sub_id: int) -> dict:
        return self._c._request("DELETE", f"/webhook-subs/{sub_id}")

    def deliveries(self, sub_id: int) -> list[dict]:
        return self._c._request("GET", f"/webhook-subs/{sub_id}/deliveries")


class AIAPI(_Section):
    def caption(self, *, topic: str, platform: Platform = "twitter", tone: str = "friendly", audience: str = "professionals") -> dict:
        return self._c._request("POST", "/ai/caption", json={"topic": topic, "platform": platform, "tone": tone, "audience": audience})

    def rewrite(self, body: str, platform: Platform) -> dict:
        return self._c._request("POST", "/ai/rewrite", json={"body": body, "platform": platform})

    def hashtags(self, body: str, platform: Platform = "twitter", limit: int = 5) -> dict:
        return self._c._request("POST", "/ai/hashtags", json={"body": body, "platform": platform, "limit": limit})


class ReportsAPI(_Section):
    def analytics_pdf(self, days: int = 30) -> bytes:
        """Return raw PDF bytes for the last `days` days."""
        return self._c._request("GET", "/reports/analytics.pdf", params={"days": days}, raw=True)


def locals_to_payload(**kwargs: Any) -> dict:
    return {k: v for k, v in kwargs.items() if v is not None}
