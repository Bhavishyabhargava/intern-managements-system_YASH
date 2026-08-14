"""Add tasks table

Revision ID: 006_add_tasks_table
Revises: 005_add_projects_table
Create Date: 2026-08-14 00:25:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "006_add_tasks_table"
down_revision: Union[str, None] = "005_add_projects_table"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "tasks",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("project_id", sa.Integer(), nullable=False),
        sa.Column("intern_id", sa.Integer(), nullable=True),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=50), server_default="TODO", nullable=False),
        sa.Column("priority", sa.String(length=50), server_default="MEDIUM", nullable=False),
        sa.Column("progress", sa.Integer(), server_default="0", nullable=False),
        sa.Column("deadline", sa.Date(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["intern_id"], ["interns.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.CheckConstraint("status IN ('TODO', 'IN_PROGRESS', 'COMPLETED', 'BLOCKED', 'OVERDUE')", name="chk_task_status"),
        sa.CheckConstraint("priority IN ('LOW', 'MEDIUM', 'HIGH')", name="chk_task_priority"),
        sa.CheckConstraint("progress >= 0 AND progress <= 100", name="chk_task_progress"),
    )
    op.create_index("idx_task_project_id", "tasks", ["project_id"], unique=False)
    op.create_index("idx_task_intern_id", "tasks", ["intern_id"], unique=False)
    op.create_index("idx_task_status", "tasks", ["status"], unique=False)
    op.create_index("idx_task_deadline", "tasks", ["deadline"], unique=False)


def downgrade() -> None:
    op.drop_index("idx_task_deadline", table_name="tasks")
    op.drop_index("idx_task_status", table_name="tasks")
    op.drop_index("idx_task_intern_id", table_name="tasks")
    op.drop_index("idx_task_project_id", table_name="tasks")
    op.drop_table("tasks")
