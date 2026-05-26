"""Meta Threads adapter — Graph-style API.

NOTE: Requires Meta app review for production publishing.
"""
from __future__ import annotations

from ._http import request
from .base import AdapterError, BaseAdapter, PostResult


class ThreadsAdapter(BaseAdapter):
    key = "threads"
    display_name = "Threads"
    supports_threads = True
    max_chars = 500
    needs_app_review = True
    API = "https://graph.threads.net/v1.0"

    def publish(self, *, credentials, body, media) -> PostResult:
        user_id = credentials.get("threads_user_id")
        token = credentials.get("access_token")
        if not (user_id and token):
            raise AdapterError("missing threads_user_id or access_token")
        # Container
        container = request(
            "POST", f"{self.API}/{user_id}/threads",
            data={"media_type": "TEXT", "text": body[: self.max_chars], "access_token": token},
        )
        creation_id = container.get("id")
        if not creation_id:
            raise AdapterError(f"container creation failed: {container}")
        # Publish
        published = request(
            "POST", f"{self.API}/{user_id}/threads_publish",
            data={"creation_id": creation_id, "access_token": token},
        )
        return PostResult(remote_id=published.get("id", ""), remote_url="", raw=published)
