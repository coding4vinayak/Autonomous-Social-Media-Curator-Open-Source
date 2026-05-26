"""X / Twitter adapter — real v2 API publishing."""
from __future__ import annotations

from urllib.parse import urlencode

from ..config import settings
from ._http import request
from .base import AdapterError, BaseAdapter, MetricSnapshot, PostResult


class TwitterAdapter(BaseAdapter):
    key = "twitter"
    display_name = "X (Twitter)"
    supports_threads = True
    max_chars = 280

    AUTH_URL = "https://twitter.com/i/oauth2/authorize"
    TOKEN_URL = "https://api.twitter.com/2/oauth2/token"
    API = "https://api.twitter.com/2"
    SCOPES = "tweet.read tweet.write users.read offline.access"

    def oauth_start_url(self, redirect_uri: str, state: str) -> str:
        return self.AUTH_URL + "?" + urlencode({
            "response_type": "code",
            "client_id": settings.TWITTER_CLIENT_ID,
            "redirect_uri": redirect_uri,
            "scope": self.SCOPES,
            "state": state,
            "code_challenge": "challenge",  # PKCE: production should generate per-state
            "code_challenge_method": "plain",
        })

    def oauth_callback(self, code: str, redirect_uri: str) -> dict:
        data = request(
            "POST", self.TOKEN_URL,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            data={
                "code": code,
                "grant_type": "authorization_code",
                "client_id": settings.TWITTER_CLIENT_ID,
                "redirect_uri": redirect_uri,
                "code_verifier": "challenge",
            },
        )
        return data  # {access_token, refresh_token, expires_in, ...}

    def publish(self, *, credentials, body, media) -> PostResult:
        token = credentials.get("access_token")
        if not token:
            raise AdapterError("missing access_token")
        # Thread split if longer than 280 chars.
        chunks = self._split(body, self.max_chars)
        reply_to = None
        first_id = None
        for chunk in chunks:
            payload = {"text": chunk}
            if reply_to:
                payload["reply"] = {"in_reply_to_tweet_id": reply_to}
            data = request(
                "POST", f"{self.API}/tweets",
                headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                json=payload,
            )
            tid = data.get("data", {}).get("id", "")
            first_id = first_id or tid
            reply_to = tid
        return PostResult(
            remote_id=first_id or "",
            remote_url=f"https://x.com/i/web/status/{first_id}" if first_id else "",
            raw={"thread_len": len(chunks)},
        )

    def fetch_metrics(self, *, credentials, remote_id) -> MetricSnapshot:
        token = credentials.get("access_token")
        if not token or not remote_id:
            return MetricSnapshot()
        data = request(
            "GET", f"{self.API}/tweets/{remote_id}",
            headers={"Authorization": f"Bearer {token}"},
            params={"tweet.fields": "public_metrics"},
        )
        m = (data.get("data") or {}).get("public_metrics", {})
        return MetricSnapshot(
            impressions=m.get("impression_count", 0),
            likes=m.get("like_count", 0),
            comments=m.get("reply_count", 0),
            shares=m.get("retweet_count", 0) + m.get("quote_count", 0),
        )

    def reply(self, *, credentials, remote_id, body) -> PostResult:
        token = credentials.get("access_token")
        data = request(
            "POST", f"{self.API}/tweets",
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            json={"text": body, "reply": {"in_reply_to_tweet_id": remote_id}},
        )
        tid = data.get("data", {}).get("id", "")
        return PostResult(remote_id=tid, remote_url=f"https://x.com/i/web/status/{tid}")

    @staticmethod
    def _split(text: str, n: int) -> list[str]:
        out, words, buf = [], text.split(), ""
        for w in words:
            if len(buf) + len(w) + 1 > n:
                out.append(buf.strip())
                buf = w + " "
            else:
                buf += w + " "
        if buf.strip():
            out.append(buf.strip())
        return out or [""]
