"""Slack adapter (Web API + incoming webhooks)."""
from .base import BaseAdapter, PostResult


class SlackAdapter(BaseAdapter):
    key = "slack"
    display_name = "Slack"
    max_chars = 40000

    def publish(self, *, credentials, body, media) -> PostResult:
        return PostResult(remote_id="stub", remote_url="https://slack.com/app/stub", raw={})
