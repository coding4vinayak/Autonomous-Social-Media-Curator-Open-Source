"""TikTok Content Posting API adapter."""
from .base import BaseAdapter, PostResult


class TikTokAdapter(BaseAdapter):
    key = "tiktok"
    display_name = "TikTok"
    supports_image = False
    max_chars = 2200

    def publish(self, *, credentials, body, media) -> PostResult:
        return PostResult(remote_id="stub", remote_url="https://tiktok.com/@stub/video/0", raw={})
