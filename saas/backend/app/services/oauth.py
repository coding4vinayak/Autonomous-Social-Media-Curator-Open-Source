"""OAuth state cache (Redis) for CSRF protection across redirect flow."""
from __future__ import annotations

import json

import redis

from ..config import settings
from ..crypto import random_token

_r = redis.from_url(settings.REDIS_URL, decode_responses=True)
_TTL = 600  # seconds


def issue_state(*, org_id: int, user_id: int, platform: str) -> str:
    state = random_token(24)
    _r.setex(
        f"oauth:state:{state}", _TTL,
        json.dumps({"org_id": org_id, "user_id": user_id, "platform": platform}),
    )
    return state


def consume_state(state: str) -> dict | None:
    raw = _r.get(f"oauth:state:{state}")
    if not raw:
        return None
    _r.delete(f"oauth:state:{state}")
    return json.loads(raw)
