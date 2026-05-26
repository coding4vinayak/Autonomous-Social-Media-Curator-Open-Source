"""Facebook Pages adapter — real Graph API."""
from __future__ import annotations

from ._http import request
from .base import AdapterError, BaseAdapter, MetricSnapshot, PostResult


class FacebookAdapter(BaseAdapter):
    key = "facebook"
    display_name = "Facebook"
    max_chars = 63206
    GRAPH = "https://graph.facebook.com/v19.0"

    def publish(self, *, credentials, body, media) -> PostResult:
        page_id = credentials.get("page_id")
        token = credentials.get("page_access_token")
        if not page_id or not token:
            raise AdapterError("missing page_id or page_access_token")
        data = request(
            "POST", f"{self.GRAPH}/{page_id}/feed",
            data={"message": body, "access_token": token},
        )
        post_id = data.get("id", "")
        return PostResult(
            remote_id=post_id, remote_url=f"https://facebook.com/{post_id}", raw=data
        )

    def fetch_metrics(self, *, credentials, remote_id) -> MetricSnapshot:
        token = credentials.get("page_access_token")
        if not token or not remote_id:
            return MetricSnapshot()
        data = request(
            "GET", f"{self.GRAPH}/{remote_id}/insights",
            params={"metric": "post_impressions,post_reactions_by_type_total", "access_token": token},
        )
        m: dict = {}
        for row in data.get("data", []):
            m[row.get("name", "")] = (row.get("values") or [{}])[0].get("value", 0)
        return MetricSnapshot(
            impressions=m.get("post_impressions", 0) or 0,
            likes=sum((m.get("post_reactions_by_type_total") or {}).values()) if isinstance(m.get("post_reactions_by_type_total"), dict) else 0,
        )
