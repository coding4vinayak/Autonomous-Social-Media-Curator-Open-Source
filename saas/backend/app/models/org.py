from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column

from ..db import Base


class Organization(Base):
    """Tenant root. `parent_org_id` enables agency / sub-workspace hierarchy."""
    __tablename__ = "organizations"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    plan: Mapped[str] = mapped_column(String(32), default="free")
    parent_org_id: Mapped[int | None] = mapped_column(ForeignKey("organizations.id"), index=True)
    brand_logo_url: Mapped[str] = mapped_column(String(512), default="")
    brand_color: Mapped[str] = mapped_column(String(16), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
