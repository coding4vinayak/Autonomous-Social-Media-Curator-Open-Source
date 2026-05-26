"""Meta Threads adapter."""
from .base import BaseAdapter, PostResult


class ThreadsAdapter(BaseAdapter):
    key = "threads"
    display_name = "Threads"
    supports_threads = True
    max_chars = 500

    def publish(self, *, credentials, body, media) -> PostResult:
        return PostResult(remote_id="stub", remote_url="https://threads.net/@stub/post/0", raw={})
