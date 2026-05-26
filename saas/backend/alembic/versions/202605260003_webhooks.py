"""webhook subscriptions + deliveries.

Revision ID: 202605260003
Revises: 202605260002
Create Date: 2026-05-26
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "202605260003"
down_revision: Union[str, None] = "202605260002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "webhook_subscriptions",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("org_id", sa.Integer, sa.ForeignKey("organizations.id"), index=True),
        sa.Column("url", sa.String(1024), nullable=False),
        sa.Column("secret", sa.String(128), nullable=False),
        sa.Column("events", sa.String(1024), server_default="*"),
        sa.Column("description", sa.String(255), server_default=""),
        sa.Column("active", sa.Boolean, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )
    op.create_table(
        "webhook_deliveries",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("subscription_id", sa.Integer, sa.ForeignKey("webhook_subscriptions.id"), index=True),
        sa.Column("event", sa.String(64), index=True),
        sa.Column("payload", sa.JSON),
        sa.Column("status_code", sa.Integer),
        sa.Column("response_body", sa.Text, server_default=""),
        sa.Column("error", sa.Text, server_default=""),
        sa.Column("attempt", sa.Integer, server_default="1"),
        sa.Column("delivered_at", sa.DateTime),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("webhook_deliveries")
    op.drop_table("webhook_subscriptions")
