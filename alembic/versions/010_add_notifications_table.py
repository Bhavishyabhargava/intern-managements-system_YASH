"""Add notifications table

Revision ID: 010_add_notifications_table
Revises: 009_add_activity_logs_table
Create Date: 2026-08-14 00:45:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "010_add_notifications_table"
down_revision: Union[str, None] = "009_add_activity_logs_table"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "notifications",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("type", sa.String(length=50), server_default="INFO", nullable=False),
        sa.Column("is_read", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.CheckConstraint("type IN ('INFO', 'SUCCESS', 'WARNING', 'ALERT')", name="chk_notification_type"),
    )
    op.create_index("idx_notification_user_id", "notifications", ["user_id"], unique=False)
    op.create_index("idx_notification_is_read", "notifications", ["is_read"], unique=False)
    op.create_index("idx_notification_created_at", "notifications", ["created_at"], unique=False)


def downgrade() -> None:
    op.drop_index("idx_notification_created_at", table_name="notifications")
    op.drop_index("idx_notification_is_read", table_name="notifications")
    op.drop_index("idx_notification_user_id", table_name="notifications")
    op.drop_table("notifications")
