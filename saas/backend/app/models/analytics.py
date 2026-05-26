from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from ..db import Base


class PostMetric(Base):
    """Time-series metrics for a posted target. One row per pull."""
    __tablename__ = "post_metrics"

    id: Mapped[int] = mapped_column(primary_key=True)
    target_id: Mapped[int] = mapped_column(ForeignKey("post_targets.id"), index=True)
    impressions: Mapped[int] = mapped_column(Integer, default=0)
    likes: Mapped[int] = mapped_column(Integer, default=0)
    comments: Mapped[int] = mapped_column(Integer, default=0)
    shares: Mapped[int] = mapped_column(Integer, default=0)
    clicks: Mapped[int] = mapped_column(Integer, default=0)
    extra: Mapped[dict] = mapped_column(JSON, default=dict)
    captured_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class EngagementEvent(Base):
    """Inbox/engagement record (mention, comment, DM, reaction)."""
    __tablename__ = "engagement_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), index=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("social_accounts.id"), index=True)
    kind: Mapped[str] = mapped_column(String(32))  # mention | reply | dm | reaction
    sentiment: Mapped[str] = mapped_column(String(16), default="neutral")
    author_handle: Mapped[str] = mapped_column(String(120), default="")
    body: Mapped[str] = mapped_column(String(2000), default="")
    remote_id: Mapped[str] = mapped_column(String(255), default="", index=True)
    handled: Mapped[str] = mapped_column(String(16), default="open")  # open | closed | snoozed
    received_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
