"""Generic outbound-webhook adapter.

Lets users wire any tool (Zapier, Make, n8n, custom HTTP endpoint, Mastodon
forks, niche networks) without writing new code. credentials = {"url": "..."}.
"""
import httpx

from .base import BaseAdapter, PostResult


class WebhookAdapter(BaseAdapter):
    key = "webhook"
    display_name = "Generic Webhook"
    max_chars = 1_000_000

    def publish(self, *, credentials, body, media) -> PostResult:
        url = credentials.get("url")
        if not url:
            raise ValueError("Webhook account missing 'url' credential")
        # The worker imports this; in real deployment use httpx async or sync.
        try:
            r = httpx.post(url, json={"body": body, "media": media}, timeout=30)
            r.raise_for_status()
            return PostResult(remote_id=str(r.status_code), remote_url=url, raw=r.json() if r.content else {})
        except Exception as e:  # noqa: BLE001
            return PostResult(remote_id="error", remote_url=url, raw={"error": str(e)})
