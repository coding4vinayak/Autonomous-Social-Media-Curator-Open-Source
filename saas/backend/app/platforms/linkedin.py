"""LinkedIn adapter — real UGC posts API."""
from __future__ import annotations

from urllib.parse import urlencode

from ..config import settings
from ._http import request
from .base import AdapterError, BaseAdapter, PostResult


class LinkedInAdapter(BaseAdapter):
    key = "linkedin"
    display_name = "LinkedIn"
    max_chars = 3000

    AUTH_URL = "https://www.linkedin.com/oauth/v2/authorization"
    TOKEN_URL = "https://www.linkedin.com/oauth/v2/accessToken"
    API = "https://api.linkedin.com/v2"
    SCOPES = "openid profile w_member_social"

    def oauth_start_url(self, redirect_uri: str, state: str) -> str:
        return self.AUTH_URL + "?" + urlencode({
            "response_type": "code",
            "client_id": settings.LINKEDIN_CLIENT_ID,
            "redirect_uri": redirect_uri,
            "scope": self.SCOPES,
            "state": state,
        })

    def oauth_callback(self, code: str, redirect_uri: str) -> dict:
        return request(
            "POST", self.TOKEN_URL,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            data={
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": redirect_uri,
                "client_id": settings.LINKEDIN_CLIENT_ID,
                "client_secret": settings.LINKEDIN_CLIENT_SECRET,
            },
        )

    def publish(self, *, credentials, body, media) -> PostResult:
        token = credentials.get("access_token")
        author = credentials.get("author_urn")  # urn:li:person:xxx OR urn:li:organization:xxx
        if not token or not author:
            raise AdapterError("missing access_token or author_urn")
        payload = {
            "author": author,
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {"text": body[: self.max_chars]},
                    "shareMediaCategory": "NONE",
                }
            },
            "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"},
        }
        data = request(
            "POST", f"{self.API}/ugcPosts",
            headers={
                "Authorization": f"Bearer {token}",
                "X-Restli-Protocol-Version": "2.0.0",
                "Content-Type": "application/json",
            },
            json=payload,
        )
        urn = data.get("id", "")
        return PostResult(remote_id=urn, remote_url=f"https://www.linkedin.com/feed/update/{urn}")
