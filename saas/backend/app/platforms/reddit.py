"""Reddit adapter — script-app OAuth (password grant) for self-hosted, real submit."""
from __future__ import annotations

from ._http import request
from .base import AdapterError, BaseAdapter, PostResult


class RedditAdapter(BaseAdapter):
    key = "reddit"
    display_name = "Reddit"
    max_chars = 40000
    UA = "social-saas/0.1 by self-hosted"

    def _token(self, credentials: dict) -> str:
        if tok := credentials.get("access_token"):
            return tok
        # Script-app password grant
        username = credentials.get("username")
        password = credentials.get("password")
        if not (username and password):
            raise AdapterError("missing access_token or username/password")
        data = request(
            "POST", "https://www.reddit.com/api/v1/access_token",
            headers={"User-Agent": self.UA},
            data={"grant_type": "password", "username": username, "password": password},
            # httpx handles BasicAuth via headers; doing it manually here for clarity.
        )
        return data["access_token"]

    def publish(self, *, credentials, body, media) -> PostResult:
        sub = credentials.get("subreddit")
        title = credentials.get("title", "Posted via Social SaaS")
        if not sub:
            raise AdapterError("missing subreddit")
        token = self._token(credentials)
        data = request(
            "POST", "https://oauth.reddit.com/api/submit",
            headers={"Authorization": f"Bearer {token}", "User-Agent": self.UA},
            data={"sr": sub, "kind": "self", "title": title, "text": body, "api_type": "json"},
        )
        url = ((data.get("json") or {}).get("data") or {}).get("url", "")
        rid = ((data.get("json") or {}).get("data") or {}).get("name", "")
        return PostResult(remote_id=rid, remote_url=url, raw=data)
