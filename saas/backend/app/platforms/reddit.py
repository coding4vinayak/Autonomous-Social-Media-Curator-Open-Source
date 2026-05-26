"""Reddit adapter (per-subreddit submissions)."""
from .base import BaseAdapter, PostResult


class RedditAdapter(BaseAdapter):
    key = "reddit"
    display_name = "Reddit"
    max_chars = 40000

    def publish(self, *, credentials, body, media) -> PostResult:
        return PostResult(remote_id="stub", remote_url="https://reddit.com/r/stub/comments/0", raw={})
