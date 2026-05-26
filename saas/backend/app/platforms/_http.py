"""Shared HTTP helper with retry + classification."""
from __future__ import annotations

import logging
from typing import Any

import httpx

from .base import AdapterError, TransientAdapterError

logger = logging.getLogger("adapter.http")


def request(
    method: str,
    url: str,
    *,
    headers: dict[str, str] | None = None,
    json: Any | None = None,
    data: Any | None = None,
    params: dict[str, Any] | None = None,
    timeout: float = 30.0,
) -> dict:
    """One-shot HTTP call. Classifies errors so the worker can retry transient ones."""
    try:
        with httpx.Client(timeout=timeout) as client:
            r = client.request(
                method, url, headers=headers, json=json, data=data, params=params
            )
    except httpx.RequestError as e:
        raise TransientAdapterError(f"network: {e}") from e

    if r.status_code in (429,) or 500 <= r.status_code < 600:
        raise TransientAdapterError(f"{r.status_code}: {r.text[:300]}")
    if r.status_code >= 400:
        raise AdapterError(f"{r.status_code}: {r.text[:500]}")
    if not r.content:
        return {}
    try:
        return r.json()
    except ValueError:
        return {"_text": r.text}
