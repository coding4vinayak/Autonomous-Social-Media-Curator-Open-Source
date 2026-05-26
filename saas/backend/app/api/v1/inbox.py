"""Hootsuite-style unified inbox across all connected platforms."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ...db import get_db
from ...deps import current_org_id
from ...models.analytics import EngagementEvent

router = APIRouter(prefix="/inbox", tags=["inbox"])


class ReplyIn(BaseModel):
    body: str


@router.get("/")
def list_events(
    handled: str = "open",
    org_id: int = Depends(current_org_id),
    db: Session = Depends(get_db),
):
    q = db.query(EngagementEvent).filter_by(org_id=org_id, handled=handled)
    return q.order_by(EngagementEvent.received_at.desc()).limit(200).all()


@router.post("/{event_id}/reply")
def reply(
    event_id: int,
    payload: ReplyIn,
    org_id: int = Depends(current_org_id),
    db: Session = Depends(get_db),
):
    ev = db.query(EngagementEvent).filter_by(id=event_id, org_id=org_id).first()
    if not ev:
        raise HTTPException(404, "Not found")
    # Replies are dispatched by the platform adapter via a worker task.
    from ...workers.tasks import send_reply
    send_reply.delay(ev.id, payload.body)
    return {"ok": True}


@router.post("/{event_id}/close")
def close_event(event_id: int, org_id: int = Depends(current_org_id), db: Session = Depends(get_db)):
    ev = db.query(EngagementEvent).filter_by(id=event_id, org_id=org_id).first()
    if not ev:
        raise HTTPException(404, "Not found")
    ev.handled = "closed"
    db.commit()
    return {"ok": True}
