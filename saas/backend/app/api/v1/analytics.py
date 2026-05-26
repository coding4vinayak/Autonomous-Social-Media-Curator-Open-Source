"""Sprout-style analytics: per-account, per-post, summary."""
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from ...db import get_db
from ...deps import current_org_id
from ...models.account import SocialAccount
from ...models.analytics import PostMetric
from ...models.post import Post, PostTarget

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary")
def summary(
    days: int = 30,
    org_id: int = Depends(current_org_id),
    db: Session = Depends(get_db),
):
    since = datetime.utcnow() - timedelta(days=days)
    rows = (
        db.query(
            SocialAccount.platform,
            func.coalesce(func.sum(PostMetric.impressions), 0).label("impressions"),
            func.coalesce(func.sum(PostMetric.likes), 0).label("likes"),
            func.coalesce(func.sum(PostMetric.comments), 0).label("comments"),
            func.coalesce(func.sum(PostMetric.shares), 0).label("shares"),
            func.coalesce(func.sum(PostMetric.clicks), 0).label("clicks"),
        )
        .join(PostTarget, PostTarget.account_id == SocialAccount.id)
        .join(PostMetric, PostMetric.target_id == PostTarget.id)
        .filter(SocialAccount.org_id == org_id, PostMetric.captured_at >= since)
        .group_by(SocialAccount.platform)
        .all()
    )
    return [r._asdict() for r in rows]


@router.get("/post/{post_id}")
def for_post(post_id: int, org_id: int = Depends(current_org_id), db: Session = Depends(get_db)):
    targets = (
        db.query(PostTarget)
        .join(Post, Post.id == PostTarget.post_id)
        .filter(Post.org_id == org_id, Post.id == post_id)
        .all()
    )
    out = []
    for t in targets:
        latest = (
            db.query(PostMetric)
            .filter_by(target_id=t.id)
            .order_by(PostMetric.captured_at.desc())
            .first()
        )
        out.append({
            "target_id": t.id,
            "account_id": t.account_id,
            "metrics": latest and {
                "impressions": latest.impressions,
                "likes": latest.likes,
                "comments": latest.comments,
                "shares": latest.shares,
                "clicks": latest.clicks,
                "captured_at": latest.captured_at,
            },
        })
    return out
