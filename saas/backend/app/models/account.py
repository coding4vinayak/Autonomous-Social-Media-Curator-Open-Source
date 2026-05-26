from datetime import datetime
from sqlalchemy import String, DateTime, ForeignKey, JSON, func
from sqlalchemy.orm import Mapped, mapped_column

from ..db import Base


class SocialAccount(Base):
    """A connected social profile for an org. One row per (org, platform, handle)."""
    __tablename__ = "social_accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    org_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), index=True)
    platform: Mapped[str] = mapped_column(String(32), index=True)  # twitter, linkedin, ...
    handle: Mapped[str] = mapped_column(String(120))
    display_name: Mapped[str] = mapped_column(String(120), default="")
    avatar_url: Mapped[str] = mapped_column(String(512), default="")
    # Encrypted at rest in production; JSON for skeleton.
    credentials: Mapped[dict] = mapped_column(JSON, default=dict)
    timezone: Mapped[str] = mapped_column(String(64), default="UTC")
    status: Mapped[str] = mapped_column(String(32), default="connected")  # connected | expired | revoked
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
