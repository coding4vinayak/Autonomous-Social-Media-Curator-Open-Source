"""Hootsuite-style unified inbox."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ...db import get_db
from ...deps import current_org_id, require_role
from ...models.analytics import EngagementEvent
from ...models.user import User

router = APIRouter(prefix="/inbox", tags=["inbox"])


class ReplyIn(BaseModel):
    body: str


@router.get("/")
def list_events(
    handled: str = "open",
    org_id: int = Depends(current_org_id),
    db: Session = Depends(get_db),
):
    return (
        db.query(EngagementEvent)
        .filter_by(org_id=org_id, handled=handled)
        .order_by(EngagementEvent.received_at.desc())
        .limit(200)
        .all()
    )


@router.post("/{event_id}/reply")
def reply(
    event_id: int,
    payload: ReplyIn,
    user: User = Depends(require_role("editor")),
    db: Session = Depends(get_db),
):
    ev = db.query(EngagementEvent).filter_by(id=event_id, org_id=user.org_id).first()
    if not ev:
        raise HTTPException(404, "Not found")
    from ...workers.tasks import send_reply
    send_reply.delay(ev.id, payload.body)
    return {"ok": True}


@router.post("/{event_id}/close")
def close_event(
    event_id: int,
    user: User = Depends(require_role("editor")),
    db: Session = Depends(get_db),
):
    ev = db.query(EngagementEvent).filter_by(id=event_id, org_id=user.org_id).first()
    if not ev:
        raise HTTPException(404, "Not found")
    ev.handled = "closed"
    db.commit()
    return {"ok": True}
