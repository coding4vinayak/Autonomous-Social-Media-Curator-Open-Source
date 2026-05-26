"""Outbound webhook delivery — fire-and-forget via Celery, HMAC-signed."""
from __future__ import annotations

import hashlib
import hmac
import json
import logging
from datetime import datetime
from typing import Any

import httpx
from sqlalchemy.orm import Session

from .. import db as _db
from ..models.webhooks import WebhookDelivery, WebhookSubscription

log = logging.getLogger("webhooks")
MAX_ATTEMPTS = 5


def fire(*, org_id: int, event: str, data: dict[str, Any]) -> int:
    """Enqueue webhook deliveries for every active sub matching `event`.

    Returns the count of subscriptions that matched. Workers do the actual HTTP.
    """
    queued = 0
    with _db.SessionLocal() as db:
        subs = db.query(WebhookSubscription).filter_by(org_id=org_id, active=True).all()
        for sub in subs:
            events = {e.strip() for e in (sub.events or "*").split(",")}
            if "*" not in events and event not in events:
                continue
            delivery = WebhookDelivery(
                subscription_id=sub.id, event=event,
                payload={"event": event, "org_id": org_id, "data": data, "ts": datetime.utcnow().isoformat()},
            )
            db.add(delivery)
            db.flush()
            queued += 1
            # Schedule via Celery if available; in tests we run it inline.
            try:
                from ..workers.tasks import deliver_webhook
                deliver_webhook.delay(delivery.id)
            except Exception:  # noqa: BLE001
                _deliver(db, delivery)
        db.commit()
    return queued


def _sign(secret: str, body: bytes) -> str:
    return hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def _deliver(db: Session, delivery: WebhookDelivery) -> None:
    sub = db.get(WebhookSubscription, delivery.subscription_id)
    if not sub or not sub.active:
        delivery.error = "subscription gone"
        return
    body = json.dumps(delivery.payload, sort_keys=True).encode()
    sig = _sign(sub.secret, body)
    try:
        with httpx.Client(timeout=15) as c:
            r = c.post(
                sub.url,
                content=body,
                headers={
                    "Content-Type": "application/json",
                    "X-Webhook-Event": delivery.event,
                    "X-Webhook-Signature": f"sha256={sig}",
                    "User-Agent": "social-scheduler/1.0",
                },
            )
        delivery.status_code = r.status_code
        delivery.response_body = r.text[:4000]
        delivery.delivered_at = datetime.utcnow()
        if r.status_code >= 400:
            delivery.error = f"HTTP {r.status_code}"
    except httpx.RequestError as e:
        delivery.error = str(e)[:1000]
        log.warning("webhook delivery failed sub=%s err=%s", sub.id, e)


def deliver_one(delivery_id: int) -> bool:
    """Worker-callable. Returns True if final state is success."""
    with _db.SessionLocal() as db:
        delivery = db.get(WebhookDelivery, delivery_id)
        if not delivery:
            return False
        _deliver(db, delivery)
        ok = delivery.status_code is not None and 200 <= (delivery.status_code or 0) < 300
        # Retry policy: enqueue another delivery row at attempt+1 if failed and < MAX
        if not ok and delivery.attempt < MAX_ATTEMPTS:
            from ..workers.tasks import deliver_webhook
            new = WebhookDelivery(
                subscription_id=delivery.subscription_id,
                event=delivery.event,
                payload=delivery.payload,
                attempt=delivery.attempt + 1,
            )
            db.add(new)
            db.flush()
            try:
                deliver_webhook.apply_async(args=[new.id], countdown=2 ** new.attempt * 30)
            except Exception:  # noqa: BLE001
                pass
        db.commit()
        return ok
