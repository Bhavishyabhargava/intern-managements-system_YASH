"""Add leave_requests table

Revision ID: 008_add_leave_requests_table
Revises: 007_add_attendance_table
Create Date: 2026-08-14 00:35:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "008_add_leave_requests_table"
down_revision: Union[str, None] = "007_add_attendance_table"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "leave_requests",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("intern_id", sa.Integer(), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=50), server_default="PENDING", nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["intern_id"], ["interns.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.CheckConstraint("status IN ('PENDING', 'APPROVED', 'REJECTED')", name="chk_leave_status"),
    )
    op.create_index("idx_leave_intern_id", "leave_requests", ["intern_id"], unique=False)
    op.create_index("idx_leave_status", "leave_requests", ["status"], unique=False)


def downgrade() -> None:
    op.drop_index("idx_leave_status", table_name="leave_requests")
    op.drop_index("idx_leave_intern_id", table_name="leave_requests")
    op.drop_table("leave_requests")
