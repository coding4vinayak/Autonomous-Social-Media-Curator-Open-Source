"""Facebook Pages adapter (Graph API)."""
from .base import BaseAdapter, PostResult


class FacebookAdapter(BaseAdapter):
    key = "facebook"
    display_name = "Facebook"
    max_chars = 63206

    def publish(self, *, credentials, body, media) -> PostResult:
        # POST /{page-id}/feed   (or /photos /videos for media)
        return PostResult(remote_id="stub", remote_url="https://facebook.com/0", raw={})
