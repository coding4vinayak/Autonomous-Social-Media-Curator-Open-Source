"""Visual calendar feed (Later-style). Returns scheduled targets in a window."""
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ...db import get_db
from ...deps import current_org_id, require_role
from ...models.post import Post, PostTarget
from ...models.user import User
from ...services.audit import record

router = APIRouter(prefix="/calendar", tags=["calendar"])


@router.get("/")
def calendar_feed(
    start: datetime,
    end: datetime,
    org_id: int = Depends(current_org_id),
    db: Session = Depends(get_db),
):
    q = (
        db.query(PostTarget, Post)
        .join(Post, Post.id == PostTarget.post_id)
        .filter(Post.org_id == org_id)
        .filter(PostTarget.scheduled_at.between(start, end))
    )
    return [
        {
            "id": t.id,
            "post_id": p.id,
            "account_id": t.account_id,
            "scheduled_at": t.scheduled_at,
            "status": t.status,
            "body": (t.body or p.body)[:280],
        }
        for t, p in q.all()
    ]


class RescheduleIn(BaseModel):
    scheduled_at: datetime


@router.patch("/{target_id}")
def reschedule(
    target_id: int,
    payload: RescheduleIn,
    user: User = Depends(require_role("editor")),
    db: Session = Depends(get_db),
):
    """Drag-and-drop reschedule: move a target to a new time."""
    target = (
        db.query(PostTarget)
        .join(Post, Post.id == PostTarget.post_id)
        .filter(PostTarget.id == target_id, Post.org_id == user.org_id)
        .first()
    )
    if not target:
        raise HTTPException(404, "Not found")
    if target.status not in ("scheduled", "draft"):
        raise HTTPException(400, f"Cannot reschedule a target in status '{target.status}'")
    target.scheduled_at = payload.scheduled_at
    target.status = "scheduled"
    record(db, org_id=user.org_id, user_id=user.id, action="calendar.reschedule",
           entity="post_target", entity_id=target.id,
           data={"new_time": payload.scheduled_at.isoformat()})
    db.commit()
    return {"id": target.id, "scheduled_at": target.scheduled_at, "status": target.status}
