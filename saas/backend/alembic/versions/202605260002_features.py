"""new tables: api_keys, invitations, verification_tokens, rss_feeds, bio_pages,
bio_links + email_verified on users + parent_org_id and brand fields on orgs.

Revision ID: 202605260002
Revises: 202605260001
Create Date: 2026-05-26
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "202605260002"
down_revision: Union[str, None] = "202605260001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("email_verified", sa.Boolean(), server_default=sa.false(), nullable=False))
    op.add_column("organizations", sa.Column("parent_org_id", sa.Integer(), sa.ForeignKey("organizations.id"), nullable=True))
    op.add_column("organizations", sa.Column("brand_logo_url", sa.String(512), server_default=""))
    op.add_column("organizations", sa.Column("brand_color", sa.String(16), server_default=""))

    op.create_table(
        "verification_tokens",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), index=True, nullable=False),
        sa.Column("kind", sa.String(32), index=True),
        sa.Column("token", sa.String(128), unique=True, index=True),
        sa.Column("expires_at", sa.DateTime),
        sa.Column("used_at", sa.DateTime),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "api_keys",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("org_id", sa.Integer, sa.ForeignKey("organizations.id"), index=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), index=True),
        sa.Column("name", sa.String(120)),
        sa.Column("key_hash", sa.String(128), unique=True, index=True),
        sa.Column("last_four", sa.String(8), server_default=""),
        sa.Column("revoked_at", sa.DateTime),
        sa.Column("last_used_at", sa.DateTime),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "invitations",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("org_id", sa.Integer, sa.ForeignKey("organizations.id"), index=True),
        sa.Column("invited_by", sa.Integer, sa.ForeignKey("users.id")),
        sa.Column("email", sa.String(255), index=True),
        sa.Column("role", sa.String(32), server_default="editor"),
        sa.Column("token", sa.String(128), unique=True, index=True),
        sa.Column("accepted", sa.Boolean, server_default=sa.false()),
        sa.Column("expires_at", sa.DateTime),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "rss_feeds",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("org_id", sa.Integer, sa.ForeignKey("organizations.id"), index=True),
        sa.Column("url", sa.String(1024)),
        sa.Column("name", sa.String(120), server_default=""),
        sa.Column("target_account_ids", sa.JSON),
        sa.Column("template", sa.Text, server_default="{title}\n\n{link}"),
        sa.Column("require_approval", sa.Boolean, server_default=sa.true()),
        sa.Column("active", sa.Boolean, server_default=sa.true()),
        sa.Column("last_polled_at", sa.DateTime),
        sa.Column("last_seen_guid", sa.String(512), server_default=""),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "bio_pages",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("org_id", sa.Integer, sa.ForeignKey("organizations.id"), index=True),
        sa.Column("slug", sa.String(64), unique=True, index=True),
        sa.Column("title", sa.String(120)),
        sa.Column("bio", sa.Text, server_default=""),
        sa.Column("avatar_url", sa.String(512), server_default=""),
        sa.Column("theme", sa.String(32), server_default="light"),
        sa.Column("published", sa.Boolean, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "bio_links",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("page_id", sa.Integer, sa.ForeignKey("bio_pages.id"), index=True),
        sa.Column("label", sa.String(120)),
        sa.Column("url", sa.String(1024)),
        sa.Column("position", sa.Integer, server_default="0"),
        sa.Column("clicks", sa.Integer, server_default="0"),
    )


def downgrade() -> None:
    for t in ("bio_links", "bio_pages", "rss_feeds", "invitations", "api_keys", "verification_tokens"):
        op.drop_table(t)
    op.drop_column("organizations", "brand_color")
    op.drop_column("organizations", "brand_logo_url")
    op.drop_column("organizations", "parent_org_id")
    op.drop_column("users", "email_verified")
