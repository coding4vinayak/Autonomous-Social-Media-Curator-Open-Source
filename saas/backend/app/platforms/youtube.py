"""YouTube Data API adapter (videos + community)."""
from .base import BaseAdapter, PostResult


class YouTubeAdapter(BaseAdapter):
    key = "youtube"
    display_name = "YouTube"
    max_chars = 5000

    def publish(self, *, credentials, body, media) -> PostResult:
        return PostResult(remote_id="stub", remote_url="https://youtube.com/watch?v=stub", raw={})
