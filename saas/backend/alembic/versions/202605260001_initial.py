"""initial schema

Revision ID: 202605260001
Revises:
Create Date: 2026-05-26
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "202605260001"
down_revision: Union[str, None] = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "organizations",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("slug", sa.String(120), nullable=False, unique=True),
        sa.Column("plan", sa.String(32), nullable=False, server_default="free"),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_organizations_slug", "organizations", ["slug"], unique=True)

    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("org_id", sa.Integer, sa.ForeignKey("organizations.id"), index=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("name", sa.String(120), nullable=False, server_default=""),
        sa.Column("role", sa.String(32), nullable=False, server_default="owner"),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "social_accounts",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("org_id", sa.Integer, sa.ForeignKey("organizations.id"), index=True, nullable=False),
        sa.Column("platform", sa.String(32), index=True, nullable=False),
        sa.Column("handle", sa.String(120), nullable=False),
        sa.Column("display_name", sa.String(120), server_default=""),
        sa.Column("avatar_url", sa.String(512), server_default=""),
        sa.Column("credentials_ct", sa.Text, server_default=""),  # encrypted JSON
        sa.Column("timezone", sa.String(64), server_default="UTC"),
        sa.Column("status", sa.String(32), server_default="connected"),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "posts",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("org_id", sa.Integer, sa.ForeignKey("organizations.id"), index=True, nullable=False),
        sa.Column("author_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("body", sa.Text, server_default=""),
        sa.Column("status", sa.String(32), server_default="draft", index=True),
        sa.Column("category", sa.String(64), server_default=""),
        sa.Column("tags", sa.JSON),
        sa.Column("meta", sa.JSON),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "post_targets",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("post_id", sa.Integer, sa.ForeignKey("posts.id"), index=True, nullable=False),
        sa.Column("account_id", sa.Integer, sa.ForeignKey("social_accounts.id"), index=True, nullable=False),
        sa.Column("body", sa.Text, server_default=""),
        sa.Column("media_ids", sa.JSON),
        sa.Column("scheduled_at", sa.DateTime, index=True),
        sa.Column("posted_at", sa.DateTime),
        sa.Column("remote_id", sa.String(255), server_default=""),
        sa.Column("remote_url", sa.String(512), server_default=""),
        sa.Column("status", sa.String(32), server_default="scheduled", index=True),
        sa.Column("error", sa.Text, server_default=""),
        sa.Column("attempts", sa.Integer, server_default="0"),
    )

    op.create_table(
        "media_assets",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("org_id", sa.Integer, sa.ForeignKey("organizations.id"), index=True),
        sa.Column("kind", sa.String(16)),
        sa.Column("url", sa.String(512)),
        sa.Column("meta", sa.JSON),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "queues",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("org_id", sa.Integer, sa.ForeignKey("organizations.id"), index=True),
        sa.Column("account_id", sa.Integer, sa.ForeignKey("social_accounts.id"), index=True),
        sa.Column("name", sa.String(120), server_default="Default"),
        sa.Column("timezone", sa.String(64), server_default="UTC"),
    )
    op.create_table(
        "queue_slots",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("queue_id", sa.Integer, sa.ForeignKey("queues.id"), index=True),
        sa.Column("weekday", sa.Integer),
        sa.Column("at", sa.Time),
    )
    op.create_table(
        "recycle_rules",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("org_id", sa.Integer, sa.ForeignKey("organizations.id"), index=True),
        sa.Column("category", sa.String(64), index=True),
        sa.Column("cadence_days", sa.Integer, server_default="30"),
        sa.Column("active", sa.Boolean, server_default=sa.true()),
        sa.Column("config", sa.JSON),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "approvals",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("org_id", sa.Integer, sa.ForeignKey("organizations.id"), index=True),
        sa.Column("post_id", sa.Integer, sa.ForeignKey("posts.id"), index=True),
        sa.Column("requested_by", sa.Integer, sa.ForeignKey("users.id")),
        sa.Column("approver_id", sa.Integer, sa.ForeignKey("users.id")),
        sa.Column("status", sa.String(32), server_default="pending"),
        sa.Column("comment", sa.Text, server_default=""),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
        sa.Column("decided_at", sa.DateTime),
    )

    op.create_table(
        "post_metrics",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("target_id", sa.Integer, sa.ForeignKey("post_targets.id"), index=True),
        sa.Column("impressions", sa.Integer, server_default="0"),
        sa.Column("likes", sa.Integer, server_default="0"),
        sa.Column("comments", sa.Integer, server_default="0"),
        sa.Column("shares", sa.Integer, server_default="0"),
        sa.Column("clicks", sa.Integer, server_default="0"),
        sa.Column("extra", sa.JSON),
        sa.Column("captured_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "engagement_events",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("org_id", sa.Integer, sa.ForeignKey("organizations.id"), index=True),
        sa.Column("account_id", sa.Integer, sa.ForeignKey("social_accounts.id"), index=True),
        sa.Column("kind", sa.String(32)),
        sa.Column("sentiment", sa.String(16), server_default="neutral"),
        sa.Column("author_handle", sa.String(120), server_default=""),
        sa.Column("body", sa.String(2000), server_default=""),
        sa.Column("remote_id", sa.String(255), server_default="", index=True),
        sa.Column("handled", sa.String(16), server_default="open"),
        sa.Column("received_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "subscriptions",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("org_id", sa.Integer, sa.ForeignKey("organizations.id"), unique=True, index=True),
        sa.Column("stripe_customer_id", sa.String(120), server_default=""),
        sa.Column("stripe_subscription_id", sa.String(120), server_default=""),
        sa.Column("plan", sa.String(32), server_default="free"),
        sa.Column("status", sa.String(32), server_default="active"),
        sa.Column("period_end", sa.DateTime),
        sa.Column("extra", sa.JSON),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("org_id", sa.Integer, sa.ForeignKey("organizations.id"), index=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id")),
        sa.Column("action", sa.String(64), index=True),
        sa.Column("entity", sa.String(64)),
        sa.Column("entity_id", sa.Integer),
        sa.Column("ip", sa.String(64), server_default=""),
        sa.Column("data", sa.JSON),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )


def downgrade() -> None:
    for t in (
        "audit_logs", "subscriptions", "engagement_events", "post_metrics",
        "approvals", "recycle_rules", "queue_slots", "queues", "media_assets",
        "post_targets", "posts", "social_accounts", "users", "organizations",
    ):
        op.drop_table(t)
