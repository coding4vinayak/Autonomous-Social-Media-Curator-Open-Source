"""Celery app + beat schedule."""
from celery import Celery
from celery.schedules import crontab

from ..config import settings

celery_app = Celery(
    "saas",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["app.workers.tasks"],
)

celery_app.conf.timezone = "UTC"
celery_app.conf.beat_schedule = {
    "dispatch-due-posts": {
        "task": "app.workers.tasks.dispatch_due_posts",
        "schedule": crontab(minute="*"),
    },
    "pull-metrics": {
        "task": "app.workers.tasks.pull_metrics",
        "schedule": crontab(minute="*/15"),
    },
    "pull-inbox": {
        "task": "app.workers.tasks.pull_inbox",
        "schedule": crontab(minute="*/5"),
    },
    "recycle-evergreen": {
        "task": "app.workers.tasks.recycle_evergreen",
        "schedule": crontab(minute=0),
    },
    "poll-rss-feeds": {
        "task": "app.workers.tasks.poll_rss_feeds",
        "schedule": crontab(minute="*/10"),
    },
    "worker-heartbeat": {
        "task": "app.workers.tasks.worker_heartbeat",
        "schedule": 60,  # every 60 seconds
    },
}
