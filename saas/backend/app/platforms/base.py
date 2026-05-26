"""Pluggable platform adapter interface."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


class AdapterError(Exception):
    """Raised by adapters for non-retryable failures."""


class TransientAdapterError(AdapterError):
    """Raised for failures the worker should retry (5xx, rate-limit)."""


@dataclass
class PostResult:
    remote_id: str
    remote_url: str
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass
class MetricSnapshot:
    impressions: int = 0
    likes: int = 0
    comments: int = 0
    shares: int = 0
    clicks: int = 0
    extra: dict[str, Any] | None = None


class BaseAdapter(ABC):
    key: str = ""
    display_name: str = ""
    supports_threads: bool = False
    supports_video: bool = True
    supports_image: bool = True
    needs_app_review: bool = False  # platforms that gate publishing behind verification
    max_chars: int = 5000

    # ---- OAuth ----------------------------------------------------------- #
    def oauth_start_url(self, redirect_uri: str, state: str) -> str:
        raise NotImplementedError(f"{self.key} does not support OAuth start")

    def oauth_callback(self, code: str, redirect_uri: str) -> dict[str, Any]:
        raise NotImplementedError(f"{self.key} does not support OAuth callback")

    # ---- Publishing / engagement ---------------------------------------- #
    @abstractmethod
    def publish(self, *, credentials: dict, body: str, media: list[dict]) -> PostResult: ...

    def fetch_metrics(self, *, credentials: dict, remote_id: str) -> MetricSnapshot:
        return MetricSnapshot()

    def fetch_inbox(self, *, credentials: dict, since_id: str | None = None) -> list[dict]:
        return []

    def reply(self, *, credentials: dict, remote_id: str, body: str) -> PostResult:
        raise NotImplementedError

    def handle_webhook(self, *, db, payload: dict, signature: str | None) -> None:
        return None
