"""Add activity_logs table

Revision ID: 009_add_activity_logs_table
Revises: 008_add_leave_requests_table
Create Date: 2026-08-14 00:40:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "009_add_activity_logs_table"
down_revision: Union[str, None] = "008_add_leave_requests_table"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "activity_logs",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("entity_type", sa.String(length=50), nullable=True),
        sa.Column("entity_id", sa.Integer(), nullable=True),
        sa.Column("details", sa.JSON(), nullable=True),
        sa.Column("ip_address", sa.String(length=45), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_activity_user_id", "activity_logs", ["user_id"], unique=False)
    op.create_index("idx_activity_action", "activity_logs", ["action"], unique=False)
    op.create_index("idx_activity_created_at", "activity_logs", ["created_at"], unique=False)


def downgrade() -> None:
    op.drop_index("idx_activity_created_at", table_name="activity_logs")
    op.drop_index("idx_activity_action", table_name="activity_logs")
    op.drop_index("idx_activity_user_id", table_name="activity_logs")
    op.drop_table("activity_logs")
