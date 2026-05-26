"""Pinterest API v5 adapter — real pin creation."""
from __future__ import annotations

from ._http import request
from .base import AdapterError, BaseAdapter, PostResult


class PinterestAdapter(BaseAdapter):
    key = "pinterest"
    display_name = "Pinterest"
    max_chars = 500
    needs_app_review = True
    API = "https://api.pinterest.com/v5"

    def publish(self, *, credentials, body, media) -> PostResult:
        token = credentials.get("access_token")
        board_id = credentials.get("board_id")
        if not token or not board_id:
            raise AdapterError("missing access_token or board_id")
        if not media:
            raise AdapterError("Pinterest requires at least one image media")
        data = request(
            "POST", f"{self.API}/pins",
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            json={
                "board_id": board_id,
                "description": body[: self.max_chars],
                "media_source": {"source_type": "image_url", "url": media[0]["url"]},
            },
        )
        pid = data.get("id", "")
        return PostResult(remote_id=pid, remote_url=f"https://pinterest.com/pin/{pid}", raw=data)
