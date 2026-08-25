"""Add projects table

Revision ID: 005_add_projects_table
Revises: 004_add_interns_table
Create Date: 2026-08-14 00:20:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "005_add_projects_table"
down_revision: Union[str, None] = "004_add_interns_table"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "projects",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("manager_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=50), server_default="ACTIVE", nullable=False),
        sa.Column("start_date", sa.Date(), nullable=True),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["manager_id"], ["managers.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.CheckConstraint("status IN ('ACTIVE', 'COMPLETED')", name="chk_project_status"),
    )
    op.create_index("idx_project_manager_id", "projects", ["manager_id"], unique=False)
    op.create_index("idx_project_status", "projects", ["status"], unique=False)


def downgrade() -> None:
    op.drop_index("idx_project_status", table_name="projects")
    op.drop_index("idx_project_manager_id", table_name="projects")
    op.drop_table("projects")
