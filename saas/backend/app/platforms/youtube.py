"""YouTube Data API adapter.

NOTE: Real video upload requires resumable upload + Google OAuth; keep stub
that returns a clear error until that flow is wired with credentials present.
"""
from __future__ import annotations

from .base import AdapterError, BaseAdapter, PostResult


class YouTubeAdapter(BaseAdapter):
    key = "youtube"
    display_name = "YouTube"
    max_chars = 5000
    needs_app_review = True

    def publish(self, *, credentials, body, media) -> PostResult:
        if not credentials.get("access_token"):
            raise AdapterError("missing access_token")
        if not media:
            raise AdapterError("YouTube requires a video media URL")
        # Real impl: googleapiclient.discovery resumable upload to videos.insert.
        raise AdapterError("YouTube upload requires resumable-upload runtime — see docs")
