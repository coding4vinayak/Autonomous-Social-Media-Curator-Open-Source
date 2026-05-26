"""Compose & schedule posts."""
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ...db import get_db
from ...deps import current_user, require_role
from ...models.account import SocialAccount
from ...models.post import Post, PostTarget
from ...models.user import User
from ...services import webhooks as webhook_svc
from ...services.approvals import maybe_request_approval
from ...services.audit import record

router = APIRouter(prefix="/posts", tags=["posts"])


class TargetIn(BaseModel):
    account_id: int
    body: str | None = None
    media_ids: list[int] = []
    scheduled_at: datetime | None = None


class PostIn(BaseModel):
    body: str
    targets: list[TargetIn]
    category: str = ""
    tags: list[str] = []
    require_approval: bool = False


class PostOut(BaseModel):
    id: int
    body: str
    status: str

    class Config:
        from_attributes = True


@router.post("/", response_model=PostOut)
def create_post(
    payload: PostIn,
    user: User = Depends(require_role("editor")),
    db: Session = Depends(get_db),
):
    if not payload.targets:
        raise HTTPException(400, "At least one target required")
    post = Post(
        org_id=user.org_id, author_id=user.id, body=payload.body,
        category=payload.category, tags=payload.tags, status="scheduled",
    )
    db.add(post)
    db.flush()

    for t in payload.targets:
        acct = db.query(SocialAccount).filter_by(id=t.account_id, org_id=user.org_id).first()
        if not acct:
            raise HTTPException(400, f"Account {t.account_id} not in org")
        db.add(PostTarget(
            post_id=post.id, account_id=acct.id,
            body=t.body or payload.body, media_ids=t.media_ids,
            scheduled_at=t.scheduled_at,
            status="scheduled" if t.scheduled_at else "draft",
        ))

    if payload.require_approval:
        maybe_request_approval(db, post, user)

    record(db, org_id=user.org_id, user_id=user.id, action="post.create",
           entity="post", entity_id=post.id)
    db.commit()
    db.refresh(post)

    # Fire webhook events
    if post.status == "scheduled":
        try:
            webhook_svc.fire(org_id=user.org_id, event="post.scheduled",
                             data={"post_id": post.id, "body": post.body[:280]})
        except Exception:  # noqa: BLE001
            pass
    elif post.status == "pending_approval":
        try:
            webhook_svc.fire(org_id=user.org_id, event="approval.requested",
                             data={"post_id": post.id, "requested_by": user.id})
        except Exception:  # noqa: BLE001
            pass

    return post


@router.get("/", response_model=list[PostOut])
def list_posts(
    status: str | None = None,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Post).filter_by(org_id=user.org_id)
    if status:
        q = q.filter_by(status=status)
    return q.order_by(Post.id.desc()).limit(200).all()


@router.delete("/{post_id}")
def delete_post(
    post_id: int,
    user: User = Depends(require_role("editor")),
    db: Session = Depends(get_db),
):
    post = db.query(Post).filter_by(id=post_id, org_id=user.org_id).first()
    if not post:
        raise HTTPException(404, "Not found")
    db.query(PostTarget).filter_by(post_id=post.id).delete()
    db.delete(post)
    record(db, org_id=user.org_id, user_id=user.id, action="post.delete",
           entity="post", entity_id=post_id)
    db.commit()
    return {"ok": True}
