"""Discord webhook / bot adapter."""
from .base import BaseAdapter, PostResult


class DiscordAdapter(BaseAdapter):
    key = "discord"
    display_name = "Discord"
    max_chars = 2000

    def publish(self, *, credentials, body, media) -> PostResult:
        # POST to webhook_url stored in credentials
        return PostResult(remote_id="stub", remote_url=credentials.get("webhook_url", ""), raw={})
