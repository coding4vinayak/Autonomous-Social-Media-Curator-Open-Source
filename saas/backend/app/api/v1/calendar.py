"""Visual calendar feed (Later-style). Returns scheduled targets in a window."""
from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ...db import get_db
from ...deps import current_org_id
from ...models.post import Post, PostTarget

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
