"""Approval workflow."""
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ...db import get_db
from ...deps import current_user, require_role
from ...models.approval import Approval
from ...models.post import Post
from ...models.user import User
from ...services import webhooks as webhook_svc
from ...services.audit import record

router = APIRouter(prefix="/approvals", tags=["approvals"])


class DecideIn(BaseModel):
    decision: str  # approved | rejected
    comment: str = ""


@router.get("/")
def list_pending(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return (
        db.query(Approval)
        .filter_by(org_id=user.org_id, status="pending")
        .order_by(Approval.created_at.desc())
        .all()
    )


@router.post("/{approval_id}")
def decide(
    approval_id: int,
    payload: DecideIn,
    user: User = Depends(require_role("approver")),
    db: Session = Depends(get_db),
):
    if payload.decision not in ("approved", "rejected"):
        raise HTTPException(400, "Invalid decision")
    appr = db.query(Approval).filter_by(id=approval_id, org_id=user.org_id).first()
    if not appr:
        raise HTTPException(404, "Not found")
    appr.status = payload.decision
    appr.comment = payload.comment
    appr.approver_id = user.id
    appr.decided_at = datetime.utcnow()
    post = db.get(Post, appr.post_id)
    if post:
        post.status = "scheduled" if payload.decision == "approved" else "draft"
    record(db, org_id=user.org_id, user_id=user.id,
           action=f"approval.{payload.decision}", entity="approval", entity_id=appr.id)
    db.commit()

    try:
        webhook_svc.fire(
            org_id=user.org_id, event="approval.decided",
            data={
                "approval_id": appr.id, "post_id": appr.post_id,
                "decision": payload.decision, "approver_id": user.id,
            },
        )
    except Exception:  # noqa: BLE001
        pass

    return {"ok": True}
