"""Customer-facing webhook subscription management."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, HttpUrl
from sqlalchemy.orm import Session

from ...crypto import random_token
from ...db import get_db
from ...deps import current_user, require_role
from ...models.user import User
from ...models.webhooks import WebhookDelivery, WebhookSubscription
from ...services.audit import record

router = APIRouter(prefix="/webhook-subs", tags=["webhook-subs"])

EVENTS = (
    "post.published",
    "post.failed",
    "post.scheduled",
    "engagement.received",
    "approval.requested",
    "approval.decided",
)


class CreateIn(BaseModel):
    url: HttpUrl
    events: list[str] = ["*"]
    description: str = ""


@router.get("/events")
def list_events() -> list[str]:
    return list(EVENTS) + ["*"]


@router.get("/")
def list_subs(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.query(WebhookSubscription).filter_by(org_id=user.org_id).all()
    return [
        {
            "id": s.id, "url": s.url, "events": s.events, "description": s.description,
            "active": s.active, "created_at": s.created_at,
        }
        for s in rows
    ]


@router.post("/")
def create_sub(
    payload: CreateIn,
    user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    bad = [e for e in payload.events if e != "*" and e not in EVENTS]
    if bad:
        raise HTTPException(400, f"Unknown events: {bad}")
    secret = random_token(32)
    sub = WebhookSubscription(
        org_id=user.org_id, url=str(payload.url), secret=secret,
        events=",".join(payload.events) if payload.events else "*",
        description=payload.description,
    )
    db.add(sub)
    db.flush()
    record(db, org_id=user.org_id, user_id=user.id, action="webhook.create",
           entity="webhook", entity_id=sub.id)
    db.commit()
    # Secret shown once on create.
    return {
        "id": sub.id, "url": sub.url, "events": sub.events,
        "description": sub.description, "secret": secret,
    }


@router.delete("/{sub_id}")
def delete_sub(
    sub_id: int,
    user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    sub = db.query(WebhookSubscription).filter_by(id=sub_id, org_id=user.org_id).first()
    if not sub:
        raise HTTPException(404, "Not found")
    record(db, org_id=user.org_id, user_id=user.id, action="webhook.delete",
           entity="webhook", entity_id=sub.id)
    db.delete(sub)
    db.commit()
    return {"ok": True}


@router.get("/{sub_id}/deliveries")
def deliveries(
    sub_id: int,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    sub = db.query(WebhookSubscription).filter_by(id=sub_id, org_id=user.org_id).first()
    if not sub:
        raise HTTPException(404, "Not found")
    rows = (
        db.query(WebhookDelivery)
        .filter_by(subscription_id=sub.id)
        .order_by(WebhookDelivery.id.desc())
        .limit(100)
        .all()
    )
    return [
        {
            "id": d.id, "event": d.event, "attempt": d.attempt,
            "status_code": d.status_code, "error": d.error,
            "delivered_at": d.delivered_at, "created_at": d.created_at,
        }
        for d in rows
    ]
