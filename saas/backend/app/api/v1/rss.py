"""Manage RSS auto-poster feeds."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, HttpUrl
from sqlalchemy.orm import Session

from ...db import get_db
from ...deps import current_user, require_role
from ...models.feeds import RSSFeed
from ...models.user import User

router = APIRouter(prefix="/rss", tags=["rss"])


class FeedIn(BaseModel):
    url: HttpUrl
    name: str = ""
    target_account_ids: list[int] = []
    template: str = "{title}\n\n{link}"
    require_approval: bool = True


@router.get("/")
def list_feeds(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.query(RSSFeed).filter_by(org_id=user.org_id).all()


@router.post("/")
def create_feed(
    payload: FeedIn,
    user: User = Depends(require_role("editor")),
    db: Session = Depends(get_db),
):
    feed = RSSFeed(
        org_id=user.org_id, url=str(payload.url), name=payload.name,
        target_account_ids=payload.target_account_ids,
        template=payload.template, require_approval=payload.require_approval,
    )
    db.add(feed)
    db.commit()
    db.refresh(feed)
    return feed


@router.delete("/{feed_id}")
def delete_feed(
    feed_id: int,
    user: User = Depends(require_role("editor")),
    db: Session = Depends(get_db),
):
    feed = db.query(RSSFeed).filter_by(id=feed_id, org_id=user.org_id).first()
    if not feed:
        raise HTTPException(404, "Not found")
    db.delete(feed)
    db.commit()
    return {"ok": True}
