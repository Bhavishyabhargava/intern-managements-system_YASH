"""Add interns table

Revision ID: 004_add_interns_table
Revises: 003_add_managers_table
Create Date: 2026-08-14 00:15:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "004_add_interns_table"
down_revision: Union[str, None] = "003_add_managers_table"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "interns",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("manager_id", sa.Integer(), nullable=True),
        sa.Column("college", sa.String(length=255), nullable=True),
        sa.Column("major", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["manager_id"], ["managers.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
        sa.UniqueConstraint("user_id", "manager_id", name="uq_intern_user_manager"),
    )
    op.create_index("idx_intern_user_id", "interns", ["user_id"], unique=True)
    op.create_index("idx_intern_manager_id", "interns", ["manager_id"], unique=False)


def downgrade() -> None:
    op.drop_index("idx_intern_manager_id", table_name="interns")
    op.drop_index("idx_intern_user_id", table_name="interns")
    op.drop_table("interns")
