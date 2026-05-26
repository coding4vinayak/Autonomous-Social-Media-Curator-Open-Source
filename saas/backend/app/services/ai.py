"""AI helpers — supports OpenAI, the legacy CrewAI curator, or a stub fallback.

When ``AI_PROVIDER=crewai`` we dynamically import the existing
``social_media_bot`` package (sibling repo) and proxy caption generation to it.
Falls back to OpenAI / stub if the import fails.
"""
from __future__ import annotations

import logging
from datetime import time
from typing import Any

import httpx

from ..config import settings

log = logging.getLogger("ai")


def _try_crewai(prompt: str) -> str | None:
    try:
        # Lazy import — only loaded when configured.
        from social_media_bot.tools.content_tools import ContentGenerationTool  # type: ignore

        return ContentGenerationTool().generate_post(prompt) or None
    except Exception as e:  # noqa: BLE001
        log.debug("crewai unavailable: %s", e)
        return None


def _llm(messages: list[dict], temperature: float = 0.7, max_tokens: int = 400) -> str:
    if settings.AI_PROVIDER == "crewai":
        text = _try_crewai(messages[-1]["content"])
        if text:
            return text
    if settings.AI_PROVIDER not in ("openai", "crewai") or not settings.OPENAI_API_KEY:
        return ""
    try:
        with httpx.Client(timeout=30) as c:
            r = c.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": settings.OPENAI_MODEL,
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                },
            )
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:  # noqa: BLE001
        log.warning("openai call failed: %s", e)
        return ""


def generate_caption(*, topic: str, platform: str, tone: str = "friendly", audience: str = "professionals") -> str:
    prompt = (
        f"Write a {platform} post about: {topic}.\n"
        f"Tone: {tone}. Audience: {audience}.\n"
        "Constraints: respect platform character limits, no hashtags unless natural, "
        "include a single CTA, no emojis unless platform expects them."
    )
    out = _llm(
        [
            {"role": "system", "content": "You are a senior social media copywriter."},
            {"role": "user", "content": prompt},
        ]
    )
    return out or f"[{platform} | {tone}] {topic} — for {audience}."


def rewrite_for_platform(body: str, platform: str) -> str:
    from ..platforms import REGISTRY

    adapter = REGISTRY.get(platform)
    limit = adapter.max_chars if adapter else 5000

    out = _llm(
        [
            {"role": "system", "content": "Rewrite social posts for the target platform's tone and length."},
            {"role": "user", "content": f"Platform: {platform}. Limit: {limit} chars.\nRewrite:\n{body}"},
        ],
        temperature=0.5,
    )
    if not out:
        if len(body) <= limit:
            return body
        return body[: limit - 1].rsplit(" ", 1)[0] + "…"
    return out[:limit]


def suggest_hashtags(body: str, platform: str = "twitter", limit: int = 5) -> list[str]:
    out = _llm(
        [
            {"role": "system", "content": "Return only a JSON array of hashtag strings."},
            {"role": "user", "content": f"Suggest {limit} hashtags for {platform} post: {body}"},
        ],
        temperature=0.3,
        max_tokens=120,
    )
    if out:
        try:
            import json

            parsed = json.loads(out)
            if isinstance(parsed, list):
                return [str(t) for t in parsed][:limit]
        except Exception:  # noqa: BLE001
            pass
    words = [w.strip("#.,!?:;()[]") for w in body.split() if len(w) > 4]
    return [f"#{w.lower()}" for w in words[:limit]]


def best_time(org_id: int, account_id: int) -> list[dict[str, Any]]:
    """Best-time-to-post derived from past PostMetric history per weekday/hour.

    Falls back to a sensible default heuristic if there's no data yet.
    """
    from sqlalchemy import func

    from ..db import SessionLocal
    from ..models.analytics import PostMetric
    from ..models.post import PostTarget

    with SessionLocal() as db:
        rows = (
            db.query(
                func.extract("dow", PostTarget.posted_at).label("dow"),
                func.extract("hour", PostTarget.posted_at).label("hr"),
                func.avg(PostMetric.impressions + PostMetric.likes * 5 + PostMetric.shares * 10).label("score"),
            )
            .join(PostMetric, PostMetric.target_id == PostTarget.id)
            .filter(PostTarget.account_id == account_id, PostTarget.posted_at.isnot(None))
            .group_by("dow", "hr")
            .order_by(func.avg(PostMetric.impressions).desc())
            .limit(7)
            .all()
        )
    if rows:
        return [
            {"weekday": int(r.dow) % 7, "at": time(hour=int(r.hr)).isoformat(), "score": float(r.score or 0)}
            for r in rows
        ]
    return [
        {"weekday": d, "at": time(hour=h).isoformat(), "score": round(1.0 - h * 0.02, 2)}
        for d in range(7) for h in (9, 12, 17)
    ]
