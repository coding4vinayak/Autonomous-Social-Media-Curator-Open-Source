from datetime import datetime, time

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, Time, func
from sqlalchemy.orm import Mapped, mapped_column

from ..db import Base


class Queue(Base):
    """Buffer-style queue: a per-account list of recurring time slots."""
    __tablename__ = "queues"

    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), index=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("social_accounts.id"), index=True)
    name: Mapped[str] = mapped_column(String(120), default="Default")
    timezone: Mapped[str] = mapped_column(String(64), default="UTC")


class QueueSlot(Base):
    __tablename__ = "queue_slots"

    id: Mapped[int] = mapped_column(primary_key=True)
    queue_id: Mapped[int] = mapped_column(ForeignKey("queues.id"), index=True)
    weekday: Mapped[int] = mapped_column(Integer)  # 0=Mon..6=Sun
    at: Mapped[time] = mapped_column(Time)


class RecycleRule(Base):
    """MeetEdgar-style evergreen recycling rule."""
    __tablename__ = "recycle_rules"

    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), index=True)
    category: Mapped[str] = mapped_column(String(64), index=True)
    cadence_days: Mapped[int] = mapped_column(Integer, default=30)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    config: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
