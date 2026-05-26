"""Symmetric encryption for at-rest secrets (OAuth tokens, API keys).

Uses Fernet (AES128-CBC + HMAC-SHA256). The 32-byte url-safe base64 key MUST be
provided via the FERNET_KEY env var in production. Generate one with:

    python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
"""
from __future__ import annotations

import base64
import json
import os
from functools import lru_cache

from cryptography.fernet import Fernet, InvalidToken

from .config import settings


@lru_cache(maxsize=1)
def _cipher() -> Fernet:
    key = settings.FERNET_KEY
    if not key:
        if settings.APP_ENV not in ("dev", "test"):
            raise RuntimeError("FERNET_KEY must be set in non-dev environments")
        key = base64.urlsafe_b64encode(settings.SECRET_KEY.encode().ljust(32, b"0")[:32]).decode()
    return Fernet(key.encode() if isinstance(key, str) else key)


def encrypt_json(data: dict) -> str:
    return _cipher().encrypt(json.dumps(data, sort_keys=True).encode()).decode()


def decrypt_json(token: str) -> dict:
    if not token:
        return {}
    try:
        return json.loads(_cipher().decrypt(token.encode()).decode())
    except InvalidToken as e:
        raise ValueError("Encrypted blob is corrupted or wrong key") from e


def random_token(nbytes: int = 32) -> str:
    return base64.urlsafe_b64encode(os.urandom(nbytes)).decode().rstrip("=")
