"""LinkedIn adapter (personal + company pages)."""
from .base import BaseAdapter, PostResult


class LinkedInAdapter(BaseAdapter):
    key = "linkedin"
    display_name = "LinkedIn"
    max_chars = 3000

    def publish(self, *, credentials, body, media) -> PostResult:
        # POST /v2/ugcPosts (personal) or /v2/posts (page)
        return PostResult(remote_id="stub", remote_url="https://linkedin.com/feed/update/urn:li:share:0", raw={})
