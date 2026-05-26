"""Evergreen recycling service (MeetEdgar pattern).

For every active RecycleRule, find published posts in the same category that
haven't been re-shared within `cadence_days` and clone them into a new draft.
"""
from datetime import datetime, timedelta

from ..db import SessionLocal
from ..models.post import Post, PostTarget
from ..models.schedule import RecycleRule


def run_once() -> int:
    created = 0
    with SessionLocal() as db:
        for rule in db.query(RecycleRule).filter_by(active=True).all():
            cutoff = datetime.utcnow() - timedelta(days=rule.cadence_days)
            candidates = (
                db.query(Post)
                .filter(Post.org_id == rule.org_id, Post.category == rule.category)
                .filter(Post.created_at <= cutoff, Post.status == "published")
                .limit(5)
                .all()
            )
            for src in candidates:
                clone = Post(
                    org_id=src.org_id,
                    author_id=src.author_id,
                    body=src.body,
                    category=src.category,
                    tags=src.tags,
                    status="draft",
                    meta={"recycled_from": src.id},
                )
                db.add(clone)
                created += 1
        db.commit()
    return created
