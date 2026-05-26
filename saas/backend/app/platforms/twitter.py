"""X / Twitter adapter (skeleton).

Real impl uses OAuth2 PKCE + the v2 REST API. Wires through `credentials` so
the same code works for any tenant's connected account.
"""
from __future__ import annotations

from typing import Any

from .base import BaseAdapter, MetricSnapshot, PostResult


class TwitterAdapter(BaseAdapter):
    key = "twitter"
    display_name = "X (Twitter)"
    supports_threads = True
    max_chars = 280

    def publish(self, *, credentials: dict, body: str, media: list[dict]) -> PostResult:
        # POST https://api.twitter.com/2/tweets  with bearer token in `credentials`
        # Real impl: split body into thread if > max_chars, upload media first.
        return PostResult(remote_id="stub", remote_url="https://x.com/stub/status/0", raw={})

    def fetch_metrics(self, *, credentials: dict, remote_id: str) -> MetricSnapshot:
        # GET /2/tweets/{id}?tweet.fields=public_metrics
        return MetricSnapshot()

    def fetch_inbox(self, *, credentials: dict, since_id: str | None = None) -> list[dict]:
        # GET /2/users/:id/mentions
        return []

    def reply(self, *, credentials: dict, remote_id: str, body: str) -> PostResult:
        return self.publish(credentials=credentials, body=body, media=[])

    def handle_webhook(self, *, db: Any, payload: dict, signature: str | None) -> None:
        # Account Activity API → store EngagementEvent rows.
        return None
