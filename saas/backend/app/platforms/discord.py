"""Discord webhook adapter — fully functional, no OAuth required."""
from __future__ import annotations

from ._http import request
from .base import AdapterError, BaseAdapter, PostResult


class DiscordAdapter(BaseAdapter):
    key = "discord"
    display_name = "Discord"
    max_chars = 2000

    def publish(self, *, credentials, body, media) -> PostResult:
        url = credentials.get("webhook_url")
        if not url:
            raise AdapterError("missing webhook_url")
        request("POST", url, json={"content": body[: self.max_chars]})
        return PostResult(remote_id="webhook", remote_url=url)
