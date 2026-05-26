"""Password hashing + JWT helpers.

Uses bcrypt directly (modern bcrypt 4.x deprecates the passlib backend).
"""
from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

import bcrypt
from jose import jwt

from .config import settings


def _bytes(p: str) -> bytes:
    # bcrypt limit is 72 bytes — clamp safely.
    return p.encode("utf-8")[:72]


def hash_password(p: str) -> str:
    return bcrypt.hashpw(_bytes(p), bcrypt.gensalt()).decode()


def verify_password(p: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(_bytes(p), hashed.encode())
    except ValueError:
        return False


def create_token(sub: str, extra: dict[str, Any] | None = None) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": sub,
        "iat": now,
        "exp": now + timedelta(minutes=settings.JWT_TTL_MIN),
        **(extra or {}),
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALG)


def decode_token(token: str) -> dict[str, Any]:
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALG])
