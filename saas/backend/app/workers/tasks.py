"""Celery tasks. Real publish/metrics/inbox loops with retry + audit."""
from __future__ import annotations

import logging
from datetime import datetime, timedelta

from ..db import SessionLocal
from ..models.account import SocialAccount
from ..models.analytics import EngagementEvent, PostMetric
from ..models.post import PostTarget
from ..platforms import REGISTRY
from ..platforms.base import TransientAdapterError
from ..services import recycle as recycle_svc
from ..services import rss as rss_svc
from ..services import webhooks as webhook_svc
from .celery_app import celery_app

log = logging.getLogger("worker")
MAX_ATTEMPTS = 5


@celery_app.task(name="app.workers.tasks.dispatch_due_posts")
def dispatch_due_posts() -> int:
    sent = 0
    with SessionLocal() as db:
        now = datetime.utcnow()
        due = (
            db.query(PostTarget)
            .filter(PostTarget.status.in_(("scheduled", "retry")))
            .filter(PostTarget.scheduled_at <= now)
            .filter(PostTarget.attempts < MAX_ATTEMPTS)
            .limit(200)
            .all()
        )
        for t in due:
            t.status = "publishing"
            t.attempts = (t.attempts or 0) + 1
            db.commit()
            try:
                acct = db.get(SocialAccount, t.account_id)
                adapter = REGISTRY.get(acct.platform) if acct else None
                if not adapter:
                    raise ValueError(f"no adapter for {acct and acct.platform}")
                result = adapter.publish(
                    credentials=acct.credentials, body=t.body, media=t.media_ids or []
                )
                t.remote_id = result.remote_id
                t.remote_url = result.remote_url
                t.posted_at = datetime.utcnow()
                t.status = "published"
                t.error = ""
                sent += 1
                # Fire outbound webhook
                try:
                    webhook_svc.fire(
                        org_id=acct.org_id, event="post.published",
                        data={
                            "target_id": t.id, "post_id": t.post_id,
                            "account_id": t.account_id, "platform": acct.platform,
                            "remote_id": t.remote_id, "remote_url": t.remote_url,
                        },
                    )
                except Exception as e:  # noqa: BLE001
                    log.warning("webhook fire failed: %s", e)
            except TransientAdapterError as e:
                t.status = "scheduled" if t.attempts < MAX_ATTEMPTS else "failed"
                t.scheduled_at = datetime.utcnow() + timedelta(minutes=2 ** t.attempts)
                t.error = str(e)[:1000]
                log.warning("transient publish error t=%s a=%s err=%s", t.id, t.attempts, e)
            except Exception as e:  # noqa: BLE001
                t.status = "failed"
                t.error = str(e)[:1000]
                log.exception("publish failed t=%s", t.id)
                if 'acct' in locals() and acct is not None:
                    try:
                        webhook_svc.fire(
                            org_id=acct.org_id, event="post.failed",
                            data={"target_id": t.id, "error": t.error},
                        )
                    except Exception:  # noqa: BLE001
                        pass
            db.commit()
    return sent


@celery_app.task(name="app.workers.tasks.pull_metrics")
def pull_metrics() -> int:
    pulled = 0
    cutoff = datetime.utcnow() - timedelta(days=30)
    with SessionLocal() as db:
        targets = (
            db.query(PostTarget)
            .filter(
                PostTarget.status == "published",
                PostTarget.remote_id != "",
                PostTarget.posted_at >= cutoff,
            )
            .limit(500)
            .all()
        )
        for t in targets:
            acct = db.get(SocialAccount, t.account_id)
            adapter = REGISTRY.get(acct.platform) if acct else None
            if not adapter:
                continue
            try:
                snap = adapter.fetch_metrics(credentials=acct.credentials, remote_id=t.remote_id)
            except Exception as e:  # noqa: BLE001
                log.warning("metrics pull failed t=%s err=%s", t.id, e)
                continue
            db.add(PostMetric(
                target_id=t.id,
                impressions=snap.impressions, likes=snap.likes, comments=snap.comments,
                shares=snap.shares, clicks=snap.clicks, extra=snap.extra or {},
            ))
            pulled += 1
        db.commit()
    return pulled


@celery_app.task(name="app.workers.tasks.pull_inbox")
def pull_inbox() -> int:
    saved = 0
    with SessionLocal() as db:
        for acct in db.query(SocialAccount).filter_by(status="connected").all():
            adapter = REGISTRY.get(acct.platform)
            if not adapter:
                continue
            try:
                events = adapter.fetch_inbox(credentials=acct.credentials)
            except Exception as e:  # noqa: BLE001
                log.warning("inbox pull failed acct=%s err=%s", acct.id, e)
                continue
            for ev in events:
                rid = ev.get("remote_id", "")
                if rid and db.query(EngagementEvent).filter_by(account_id=acct.id, remote_id=rid).first():
                    continue
                db.add(EngagementEvent(
                    org_id=acct.org_id, account_id=acct.id,
                    kind=ev.get("kind", "mention"),
                    sentiment=ev.get("sentiment", "neutral"),
                    author_handle=ev.get("author_handle", ""),
                    body=(ev.get("body") or "")[:2000],
                    remote_id=rid,
                ))
                saved += 1
                try:
                    webhook_svc.fire(
                        org_id=acct.org_id, event="engagement.received",
                        data={
                            "account_id": acct.id, "platform": acct.platform,
                            "kind": ev.get("kind", "mention"),
                            "author_handle": ev.get("author_handle", ""),
                            "body": (ev.get("body") or "")[:280],
                            "remote_id": rid,
                        },
                    )
                except Exception:  # noqa: BLE001
                    pass
        db.commit()
    return saved


@celery_app.task(name="app.workers.tasks.send_reply")
def send_reply(event_id: int, body: str) -> bool:
    with SessionLocal() as db:
        ev = db.get(EngagementEvent, event_id)
        if not ev:
            return False
        acct = db.get(SocialAccount, ev.account_id)
        adapter = REGISTRY.get(acct.platform) if acct else None
        if not adapter:
            return False
        try:
            adapter.reply(credentials=acct.credentials, remote_id=ev.remote_id, body=body)
        except Exception as e:  # noqa: BLE001
            log.exception("reply failed: %s", e)
            return False
        ev.handled = "closed"
        db.commit()
    return True


@celery_app.task(name="app.workers.tasks.recycle_evergreen")
def recycle_evergreen() -> int:
    return recycle_svc.run_once()


@celery_app.task(name="app.workers.tasks.poll_rss_feeds")
def poll_rss_feeds() -> int:
    return rss_svc.run_once()


@celery_app.task(name="app.workers.tasks.deliver_webhook", bind=True)
def deliver_webhook(self, delivery_id: int) -> bool:  # noqa: ANN001
    return webhook_svc.deliver_one(delivery_id)



@celery_app.task(name="app.workers.tasks.worker_heartbeat")
def worker_heartbeat() -> bool:
    """Write a heartbeat key so /status can verify the worker is alive."""
    import redis as _redis

    from ..config import settings

    try:
        r = _redis.from_url(settings.REDIS_URL)
        r.setex("worker:heartbeat", 120, "alive")
        return True
    except Exception:  # noqa: BLE001
        return False
