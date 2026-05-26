"""Mastodon adapter — fully functional, instance per-account."""
from __future__ import annotations

from ._http import request
from .base import AdapterError, BaseAdapter, MetricSnapshot, PostResult


class MastodonAdapter(BaseAdapter):
    key = "mastodon"
    display_name = "Mastodon"
    max_chars = 500

    def _base(self, credentials: dict) -> str:
        instance = credentials.get("instance")
        if not instance:
            raise AdapterError("missing instance URL in credentials")
        return instance.rstrip("/")

    def publish(self, *, credentials, body, media) -> PostResult:
        token = credentials.get("access_token")
        if not token:
            raise AdapterError("missing access_token")
        data = request(
            "POST", f"{self._base(credentials)}/api/v1/statuses",
            headers={"Authorization": f"Bearer {token}"},
            data={"status": body[: self.max_chars]},
        )
        return PostResult(remote_id=str(data.get("id", "")), remote_url=data.get("url", ""), raw=data)

    def fetch_metrics(self, *, credentials, remote_id) -> MetricSnapshot:
        token = credentials.get("access_token")
        data = request(
            "GET", f"{self._base(credentials)}/api/v1/statuses/{remote_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        return MetricSnapshot(
            likes=data.get("favourites_count", 0),
            shares=data.get("reblogs_count", 0),
            comments=data.get("replies_count", 0),
        )

    def reply(self, *, credentials, remote_id, body) -> PostResult:
        token = credentials.get("access_token")
        data = request(
            "POST", f"{self._base(credentials)}/api/v1/statuses",
            headers={"Authorization": f"Bearer {token}"},
            data={"status": body[: self.max_chars], "in_reply_to_id": remote_id},
        )
        return PostResult(remote_id=str(data.get("id", "")), remote_url=data.get("url", ""))
