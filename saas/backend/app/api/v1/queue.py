"""Buffer-style per-account queue: define recurring slots, fill them with drafts."""
from datetime import time

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ...db import get_db
from ...deps import current_org_id
from ...models.schedule import Queue, QueueSlot

router = APIRouter(prefix="/queues", tags=["queue"])


class SlotIn(BaseModel):
    weekday: int  # 0=Mon..6=Sun
    at: time


class QueueIn(BaseModel):
    account_id: int
    name: str = "Default"
    timezone: str = "UTC"
    slots: list[SlotIn] = []


@router.post("/")
def create_queue(
    payload: QueueIn,
    org_id: int = Depends(current_org_id),
    db: Session = Depends(get_db),
):
    q = Queue(org_id=org_id, account_id=payload.account_id, name=payload.name, timezone=payload.timezone)
    db.add(q)
    db.flush()
    for s in payload.slots:
        db.add(QueueSlot(queue_id=q.id, weekday=s.weekday, at=s.at))
    db.commit()
    return {"id": q.id}


@router.get("/")
def list_queues(org_id: int = Depends(current_org_id), db: Session = Depends(get_db)):
    return [
        {
            "id": q.id,
            "account_id": q.account_id,
            "name": q.name,
            "timezone": q.timezone,
            "slots": [
                {"weekday": s.weekday, "at": s.at.isoformat()}
                for s in db.query(QueueSlot).filter_by(queue_id=q.id).all()
            ],
        }
        for q in db.query(Queue).filter_by(org_id=org_id).all()
    ]


@router.delete("/{queue_id}")
def delete_queue(queue_id: int, org_id: int = Depends(current_org_id), db: Session = Depends(get_db)):
    q = db.query(Queue).filter_by(id=queue_id, org_id=org_id).first()
    if not q:
        raise HTTPException(404, "Not found")
    db.query(QueueSlot).filter_by(queue_id=q.id).delete()
    db.delete(q)
    db.commit()
    return {"ok": True}
