"""Instagram Business / Creator adapter — Graph API container flow.

NOTE: Requires Meta app review (Instagram Content Publishing permissions) for
publishing on behalf of arbitrary IG Business accounts.
"""
from __future__ import annotations

from ._http import request
from .base import AdapterError, BaseAdapter, PostResult


class InstagramAdapter(BaseAdapter):
    key = "instagram"
    display_name = "Instagram"
    max_chars = 2200
    needs_app_review = True
    GRAPH = "https://graph.facebook.com/v19.0"

    def publish(self, *, credentials, body, media) -> PostResult:
        ig_id = credentials.get("ig_user_id")
        token = credentials.get("access_token")
        if not (ig_id and token):
            raise AdapterError("missing ig_user_id or access_token")
        if not media:
            raise AdapterError("Instagram requires at least one image or video")
        # 1. Create container
        first = media[0]
        container = request(
            "POST", f"{self.GRAPH}/{ig_id}/media",
            data={
                "image_url" if first.get("kind", "image") == "image" else "video_url": first["url"],
                "caption": body[: self.max_chars],
                "access_token": token,
            },
        )
        creation_id = container.get("id")
        if not creation_id:
            raise AdapterError(f"container creation failed: {container}")
        # 2. Publish
        published = request(
            "POST", f"{self.GRAPH}/{ig_id}/media_publish",
            data={"creation_id": creation_id, "access_token": token},
        )
        post_id = published.get("id", "")
        return PostResult(remote_id=post_id, remote_url=f"https://instagram.com/p/{post_id}", raw=published)
