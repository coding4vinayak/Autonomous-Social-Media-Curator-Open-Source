"""AI helpers. Pluggable provider — defaults to OpenAI but can swap to local LLM.

This module reuses the CrewAI-based curator from the legacy `social_media_bot`
package when available, falling back to direct LLM calls.
"""
from __future__ import annotations

from datetime import time

from ..config import settings


# ---- Caption / rewrite ------------------------------------------------- #
def generate_caption(*, topic: str, platform: str, tone: str, audience: str) -> str:
    """Tweet Hunter-style hook generator. Real impl calls LLM."""
    if not settings.OPENAI_API_KEY:
        return f"[{platform} | {tone}] {topic} — for {audience}."
    # TODO: call OpenAI / Bedrock / local model.
    return f"[{platform} | {tone}] {topic} — for {audience}."


def rewrite_for_platform(body: str, platform: str) -> str:
    """Adjust length, hashtags, CTA per platform's norms."""
    from ..platforms import REGISTRY

    adapter = REGISTRY.get(platform)
    if not adapter:
        return body
    if len(body) <= adapter.max_chars:
        return body
    return body[: adapter.max_chars - 1].rsplit(" ", 1)[0] + "…"


def suggest_hashtags(body: str, platform: str, limit: int = 5) -> list[str]:
    """Naive baseline; real impl uses an LLM + per-platform trending data."""
    words = [w.strip("#.,!?:;()[]") for w in body.split() if len(w) > 4]
    return [f"#{w.lower()}" for w in words[:limit]]


# ---- Best-time-to-post ------------------------------------------------- #
def best_time(org_id: int, account_id: int) -> list[dict]:
    """Sprout-style best-time. Real impl reads PostMetric history per weekday."""
    return [
        {"weekday": d, "at": time(hour=h).isoformat(), "score": round(1.0 - h * 0.02, 2)}
        for d in range(7) for h in (9, 12, 17)
    ]
