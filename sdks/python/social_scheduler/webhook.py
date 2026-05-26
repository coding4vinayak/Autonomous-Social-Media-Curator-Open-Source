"""Inbound webhook signature verification."""
from __future__ import annotations

import hashlib
import hmac


def verify_webhook(raw_body: bytes | str, signature: str | None, secret: str) -> bool:
    """Verify an HMAC-SHA256 signature against the raw request body.

    The signature header is ``X-Webhook-Signature: sha256=<hex>``.
    """
    if not signature or not secret:
        return False
    provided = signature[7:] if signature.startswith("sha256=") else signature
    body = raw_body.encode() if isinstance(raw_body, str) else raw_body
    expected = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(provided, expected)
