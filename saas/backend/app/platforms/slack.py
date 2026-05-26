"""Slack adapter — incoming webhook (simplest) or chat.postMessage."""
from __future__ import annotations

from ._http import request
from .base import AdapterError, BaseAdapter, PostResult


class SlackAdapter(BaseAdapter):
    key = "slack"
    display_name = "Slack"
    max_chars = 40000

    def publish(self, *, credentials, body, media) -> PostResult:
        # Mode 1: incoming webhook
        if url := credentials.get("webhook_url"):
            request("POST", url, json={"text": body})
            return PostResult(remote_id="webhook", remote_url=url)
        # Mode 2: bot token + channel
        token = credentials.get("bot_token")
        channel = credentials.get("channel_id")
        if not token or not channel:
            raise AdapterError("provide webhook_url OR bot_token+channel_id")
        data = request(
            "POST", "https://slack.com/api/chat.postMessage",
            headers={"Authorization": f"Bearer {token}"},
            json={"channel": channel, "text": body},
        )
        if not data.get("ok"):
            raise AdapterError(f"slack: {data.get('error', 'unknown')}")
        return PostResult(remote_id=data.get("ts", ""), remote_url="", raw=data)
