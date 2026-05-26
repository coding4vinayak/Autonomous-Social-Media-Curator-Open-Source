"""Mastodon adapter (instance URL stored in credentials)."""
from .base import BaseAdapter, PostResult


class MastodonAdapter(BaseAdapter):
    key = "mastodon"
    display_name = "Mastodon"
    max_chars = 500

    def publish(self, *, credentials, body, media) -> PostResult:
        return PostResult(remote_id="stub", remote_url=f"{credentials.get('instance', '')}/@stub", raw={})
