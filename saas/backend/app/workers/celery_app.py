"""Celery app + beat schedule.

Two cron-style jobs do the heavy lifting:
  * dispatch_due_posts — every minute, picks scheduled targets that are due.
  * pull_metrics       — every 15 min, refreshes metrics + inbox per account.
  * recycle_evergreen  — hourly, pushes evergreen posts back into queues.
"""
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
}
