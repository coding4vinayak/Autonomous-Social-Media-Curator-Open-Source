"""Pinterest API adapter (pins + boards)."""
from .base import BaseAdapter, PostResult


class PinterestAdapter(BaseAdapter):
    key = "pinterest"
    display_name = "Pinterest"
    max_chars = 500

    def publish(self, *, credentials, body, media) -> PostResult:
        return PostResult(remote_id="stub", remote_url="https://pinterest.com/pin/stub", raw={})
