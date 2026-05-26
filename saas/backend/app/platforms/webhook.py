"""Generic outbound-webhook adapter — escape hatch to Zapier/Make/n8n/etc."""
from __future__ import annotations

from ._http import request
from .base import AdapterError, BaseAdapter, PostResult


class WebhookAdapter(BaseAdapter):
    key = "webhook"
    display_name = "Generic Webhook"
    max_chars = 1_000_000

    def publish(self, *, credentials, body, media) -> PostResult:
        url = credentials.get("url")
        if not url:
            raise AdapterError("missing url")
        secret = credentials.get("secret", "")
        headers = {"X-Webhook-Secret": secret} if secret else {}
        data = request("POST", url, headers=headers, json={"body": body, "media": media})
        return PostResult(remote_id="ok", remote_url=url, raw=data)
