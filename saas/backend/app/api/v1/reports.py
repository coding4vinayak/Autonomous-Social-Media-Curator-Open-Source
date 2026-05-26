"""PDF report endpoints."""
from __future__ import annotations

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Response
from sqlalchemy import func
from sqlalchemy.orm import Session

from ...db import get_db
from ...deps import current_user
from ...models.account import SocialAccount
from ...models.analytics import PostMetric
from ...models.org import Organization
from ...models.post import Post, PostTarget
from ...models.user import User
from ...services import pdf as pdf_svc

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/analytics.pdf")
def analytics_pdf(
    days: int = 30,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    since = datetime.utcnow() - timedelta(days=days)
    rows = (
        db.query(
            SocialAccount.platform.label("platform"),
            func.coalesce(func.sum(PostMetric.impressions), 0).label("impressions"),
            func.coalesce(func.sum(PostMetric.likes), 0).label("likes"),
            func.coalesce(func.sum(PostMetric.comments), 0).label("comments"),
            func.coalesce(func.sum(PostMetric.shares), 0).label("shares"),
            func.coalesce(func.sum(PostMetric.clicks), 0).label("clicks"),
        )
        .join(PostTarget, PostTarget.account_id == SocialAccount.id)
        .join(PostMetric, PostMetric.target_id == PostTarget.id)
        .filter(SocialAccount.org_id == user.org_id, PostMetric.captured_at >= since)
        .group_by(SocialAccount.platform)
        .all()
    )

    top = (
        db.query(Post)
        .filter(Post.org_id == user.org_id, Post.status == "published")
        .order_by(Post.id.desc())
        .limit(5)
        .all()
    )

    org = db.get(Organization, user.org_id)
    data = pdf_svc.analytics_report(
        org_name=org.name if org else "Workspace",
        brand_color=(org.brand_color if org else "") or "#0f172a",
        days=days,
        rows=[r._asdict() for r in rows],
        top_posts=[{"id": p.id, "body": p.body} for p in top],
    )
    return Response(
        content=data,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="report-{days}d.pdf"'},
    )
