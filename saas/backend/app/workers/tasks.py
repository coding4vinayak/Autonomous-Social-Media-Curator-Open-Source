"""Worker tasks. Kept thin — real logic lives in `app.services`."""
from datetime import datetime

from .celery_app import celery_app
from ..db import SessionLocal
from ..models.account import SocialAccount
from ..models.analytics import EngagementEvent, PostMetric
from ..models.post import PostTarget
from ..platforms import REGISTRY
from ..services import recycle as recycle_svc


@celery_app.task
def dispatch_due_posts() -> int:
    """Find all PostTargets whose scheduled_at has passed and publish them."""
    sent = 0
    with SessionLocal() as db:
        now = datetime.utcnow()
        due = (
            db.query(PostTarget)
            .filter(PostTarget.status == "scheduled")
            .filter(PostTarget.scheduled_at <= now)
            .limit(200)
            .all()
        )
        for target in due:
            target.status = "publishing"
            db.commit()
            try:
                acct = db.get(SocialAccount, target.account_id)
                adapter = REGISTRY.get(acct.platform) if acct else None
                if not adapter:
                    raise ValueError(f"No adapter for {acct and acct.platform}")
                result = adapter.publish(
                    credentials=acct.credentials, body=target.body, media=target.media_ids or []
                )
                target.remote_id = result.remote_id
                target.remote_url = result.remote_url
                target.posted_at = datetime.utcnow()
                target.status = "published"
                sent += 1
            except Exception as e:  # noqa: BLE001
                target.status = "failed"
                target.error = str(e)[:1000]
            db.commit()
    return sent


@celery_app.task
def pull_metrics() -> int:
    """Refresh metrics for all published targets posted in last 30 days."""
    pulled = 0
    with SessionLocal() as db:
        targets = (
            db.query(PostTarget)
            .filter(PostTarget.status == "published", PostTarget.remote_id != "")
            .limit(500)
            .all()
        )
        for t in targets:
            acct = db.get(SocialAccount, t.account_id)
            adapter = REGISTRY.get(acct.platform) if acct else None
            if not adapter:
                continue
            snap = adapter.fetch_metrics(credentials=acct.credentials, remote_id=t.remote_id)
            db.add(PostMetric(
                target_id=t.id,
                impressions=snap.impressions,
                likes=snap.likes,
                comments=snap.comments,
                shares=snap.shares,
                clicks=snap.clicks,
                extra=snap.extra or {},
            ))
            pulled += 1
        db.commit()
    return pulled


@celery_app.task
def pull_inbox() -> int:
    """Poll mentions / DMs / comments per connected account."""
    saved = 0
    with SessionLocal() as db:
        for acct in db.query(SocialAccount).filter_by(status="connected").all():
            adapter = REGISTRY.get(acct.platform)
            if not adapter:
                continue
            for ev in adapter.fetch_inbox(credentials=acct.credentials):
                # de-dup by remote_id
                exists = db.query(EngagementEvent).filter_by(
                    account_id=acct.id, remote_id=ev.get("remote_id", "")
                ).first()
                if exists:
                    continue
                db.add(EngagementEvent(
                    org_id=acct.org_id,
                    account_id=acct.id,
                    kind=ev.get("kind", "mention"),
                    sentiment=ev.get("sentiment", "neutral"),
                    author_handle=ev.get("author_handle", ""),
                    body=ev.get("body", "")[:2000],
                    remote_id=ev.get("remote_id", ""),
                ))
                saved += 1
        db.commit()
    return saved


@celery_app.task
def send_reply(event_id: int, body: str) -> bool:
    with SessionLocal() as db:
        ev = db.get(EngagementEvent, event_id)
        if not ev:
            return False
        acct = db.get(SocialAccount, ev.account_id)
        adapter = REGISTRY.get(acct.platform) if acct else None
        if not adapter:
            return False
        adapter.reply(credentials=acct.credentials, remote_id=ev.remote_id, body=body)
        ev.handled = "closed"
        db.commit()
    return True


@celery_app.task
def recycle_evergreen() -> int:
    """MeetEdgar-style: re-queue evergreen posts from active categories."""
    return recycle_svc.run_once()
