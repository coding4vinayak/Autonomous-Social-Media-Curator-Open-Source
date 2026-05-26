"""Bluesky AT Protocol adapter."""
from .base import BaseAdapter, PostResult


class BlueskyAdapter(BaseAdapter):
    key = "bluesky"
    display_name = "Bluesky"
    max_chars = 300

    def publish(self, *, credentials, body, media) -> PostResult:
        return PostResult(remote_id="stub", remote_url="https://bsky.app/profile/stub/post/0", raw={})
