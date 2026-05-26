"""Telegram Bot API adapter."""
from .base import BaseAdapter, PostResult


class TelegramAdapter(BaseAdapter):
    key = "telegram"
    display_name = "Telegram"
    max_chars = 4096

    def publish(self, *, credentials, body, media) -> PostResult:
        # POST https://api.telegram.org/bot{token}/sendMessage
        return PostResult(remote_id="stub", remote_url="https://t.me/stub/0", raw={})
