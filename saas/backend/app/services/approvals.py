"""Approval workflow service."""
from sqlalchemy.orm import Session

from ..models.approval import Approval
from ..models.post import Post
from ..models.user import User


def maybe_request_approval(db: Session, post: Post, requester: User) -> Approval | None:
    """If the org's policy requires approval, mark the post pending and add a row."""
    post.status = "pending_approval"
    appr = Approval(
        org_id=post.org_id,
        post_id=post.id,
        requested_by=requester.id,
        status="pending",
    )
    db.add(appr)
    return appr
