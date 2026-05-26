"""Instagram Business / Creator adapter (Graph API)."""
from .base import BaseAdapter, PostResult


class InstagramAdapter(BaseAdapter):
    key = "instagram"
    display_name = "Instagram"
    max_chars = 2200

    def publish(self, *, credentials, body, media) -> PostResult:
        # 1) create container, 2) publish container
        return PostResult(remote_id="stub", remote_url="https://instagram.com/p/stub", raw={})
