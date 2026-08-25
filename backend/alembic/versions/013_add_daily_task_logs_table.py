"""Add daily task logs table for intern daily work logging and manager reviews

Revision ID: 013_add_daily_task_logs_table
Revises: 012_add_chat_messages_table
Create Date: 2026-08-25 11:50:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "013_add_daily_task_logs_table"
down_revision: Union[str, None] = "012_add_chat_messages_table"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "daily_task_logs",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("intern_id", sa.Integer(), nullable=False),
        sa.Column("log_date", sa.Date(), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("tasks_completed", sa.Text(), nullable=False),
        sa.Column("tasks_planned", sa.Text(), nullable=True),
        sa.Column("challenges_blockers", sa.Text(), nullable=True),
        sa.Column("hours_spent", sa.Float(), server_default="8.0", nullable=False),
        sa.Column("link_url", sa.String(length=500), nullable=True),
        sa.Column("status", sa.String(length=50), server_default="PENDING", nullable=False),
        sa.Column("manager_feedback", sa.Text(), nullable=True),
        sa.Column("reviewed_by_id", sa.Integer(), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(
            ["intern_id"],
            ["interns.id"],
            name="fk_daily_task_logs_intern_id_interns",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["reviewed_by_id"],
            ["managers.id"],
            name="fk_daily_task_logs_reviewed_by_id_managers",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_daily_task_logs"),
        sa.UniqueConstraint("intern_id", "log_date", name="uq_intern_daily_log_date"),
    )
    op.create_index("idx_daily_log_intern_date", "daily_task_logs", ["intern_id", "log_date"])
    op.create_index("idx_daily_log_status", "daily_task_logs", ["status"])
    op.create_index("idx_daily_log_created_at", "daily_task_logs", ["created_at"])


def downgrade() -> None:
    op.drop_index("idx_daily_log_created_at", table_name="daily_task_logs")
    op.drop_index("idx_daily_log_status", table_name="daily_task_logs")
    op.drop_index("idx_daily_log_intern_date", table_name="daily_task_logs")
    op.drop_table("daily_task_logs")
