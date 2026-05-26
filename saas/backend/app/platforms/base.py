"""Pluggable platform adapter interface.

Every platform integration implements this contract. The scheduler/worker only
calls these methods, so adding a new network is "implement BaseAdapter, register".
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class PostResult:
    remote_id: str
    remote_url: str
    raw: dict[str, Any]


@dataclass
class MetricSnapshot:
    impressions: int = 0
    likes: int = 0
    comments: int = 0
    shares: int = 0
    clicks: int = 0
    extra: dict[str, Any] | None = None


class BaseAdapter(ABC):
    """One per platform. Stateless; receives credentials each call."""

    key: str = ""               # url-safe identifier ("twitter")
    display_name: str = ""      # human label ("X (Twitter)")
    supports_threads: bool = False
    supports_video: bool = True
    supports_image: bool = True
    max_chars: int = 5000

    # ---- OAuth / connect ------------------------------------------------- #
    def oauth_start_url(self, redirect_uri: str, state: str) -> str:
        """Return the URL the user is redirected to to authorise the app."""
        raise NotImplementedError

    def oauth_callback(self, code: str, redirect_uri: str) -> dict[str, Any]:
        """Exchange `code` for credentials we can store on SocialAccount."""
        raise NotImplementedError

    # ---- Publishing ------------------------------------------------------ #
    @abstractmethod
    def publish(self, *, credentials: dict, body: str, media: list[dict]) -> PostResult:
        ...

    # ---- Engagement ------------------------------------------------------ #
    def fetch_metrics(self, *, credentials: dict, remote_id: str) -> MetricSnapshot:
        return MetricSnapshot()

    def fetch_inbox(self, *, credentials: dict, since_id: str | None = None) -> list[dict]:
        return []

    def reply(self, *, credentials: dict, remote_id: str, body: str) -> PostResult:
        raise NotImplementedError

    def handle_webhook(self, *, db, payload: dict, signature: str | None) -> None:
        """Default: no-op. Override per platform."""
        return None
