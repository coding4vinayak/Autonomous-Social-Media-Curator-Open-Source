"""Telegram Bot API adapter — fully functional."""
from __future__ import annotations

from ._http import request
from .base import AdapterError, BaseAdapter, PostResult


class TelegramAdapter(BaseAdapter):
    key = "telegram"
    display_name = "Telegram"
    max_chars = 4096

    def publish(self, *, credentials, body, media) -> PostResult:
        token = credentials.get("bot_token")
        chat_id = credentials.get("chat_id")
        if not token or not chat_id:
            raise AdapterError("missing bot_token or chat_id")
        data = request(
            "POST", f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat_id, "text": body[: self.max_chars]},
        )
        result = data.get("result") or {}
        msg_id = str(result.get("message_id", ""))
        return PostResult(remote_id=msg_id, remote_url=f"https://t.me/c/{chat_id}/{msg_id}")
