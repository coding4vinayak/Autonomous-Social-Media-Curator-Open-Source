"""Bluesky AT Protocol adapter — fully functional."""
from __future__ import annotations

from datetime import UTC, datetime

from ._http import request
from .base import AdapterError, BaseAdapter, PostResult


class BlueskyAdapter(BaseAdapter):
    key = "bluesky"
    display_name = "Bluesky"
    max_chars = 300
    PDS = "https://bsky.social/xrpc"

    def _session(self, credentials: dict) -> dict:
        """Resolve to {accessJwt, did}. Will create a session from app password if needed."""
        if "access_jwt" in credentials and "did" in credentials:
            return {"accessJwt": credentials["access_jwt"], "did": credentials["did"]}
        identifier = credentials.get("handle")
        password = credentials.get("app_password")
        if not identifier or not password:
            raise AdapterError("missing handle/app_password or access_jwt/did")
        data = request(
            "POST", f"{self.PDS}/com.atproto.server.createSession",
            json={"identifier": identifier, "password": password},
        )
        return {"accessJwt": data["accessJwt"], "did": data["did"]}

    def publish(self, *, credentials, body, media) -> PostResult:
        s = self._session(credentials)
        record = {
            "$type": "app.bsky.feed.post",
            "text": body[: self.max_chars],
            "createdAt": datetime.now(UTC).isoformat(),
        }
        data = request(
            "POST", f"{self.PDS}/com.atproto.repo.createRecord",
            headers={"Authorization": f"Bearer {s['accessJwt']}"},
            json={"repo": s["did"], "collection": "app.bsky.feed.post", "record": record},
        )
        uri = data.get("uri", "")
        return PostResult(remote_id=uri, remote_url=f"https://bsky.app/profile/{s['did']}/post/{uri.rsplit('/', 1)[-1]}")
