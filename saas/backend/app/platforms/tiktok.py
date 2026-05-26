"""TikTok Content Posting API adapter.

NOTE: Requires TikTok app review for production. Init+upload+publish flow.
"""
from __future__ import annotations

from ._http import request
from .base import AdapterError, BaseAdapter, PostResult


class TikTokAdapter(BaseAdapter):
    key = "tiktok"
    display_name = "TikTok"
    supports_image = False
    max_chars = 2200
    needs_app_review = True
    API = "https://open.tiktokapis.com/v2"

    def publish(self, *, credentials, body, media) -> PostResult:
        token = credentials.get("access_token")
        if not token:
            raise AdapterError("missing access_token")
        if not media or not media[0].get("url"):
            raise AdapterError("TikTok requires a video URL in media")
        init = request(
            "POST", f"{self.API}/post/publish/video/init/",
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            json={
                "post_info": {"title": body[: self.max_chars], "privacy_level": "PUBLIC_TO_EVERYONE"},
                "source_info": {"source": "PULL_FROM_URL", "video_url": media[0]["url"]},
            },
        )
        publish_id = (init.get("data") or {}).get("publish_id", "")
        return PostResult(remote_id=publish_id, remote_url="", raw=init)
