"""Add attendance table

Revision ID: 007_add_attendance_table
Revises: 006_add_tasks_table
Create Date: 2026-08-14 00:30:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "007_add_attendance_table"
down_revision: Union[str, None] = "006_add_tasks_table"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "attendance",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("intern_id", sa.Integer(), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("check_in_time", sa.Time(), nullable=True),
        sa.Column("check_out_time", sa.Time(), nullable=True),
        sa.Column("status", sa.String(length=50), server_default="ABSENT", nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.ForeignKeyConstraint(["intern_id"], ["interns.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("intern_id", "date", name="uq_attendance_intern_date"),
        sa.CheckConstraint("status IN ('PRESENT', 'HALF_DAY', 'ABSENT', 'LEAVE')", name="chk_attendance_status"),
    )
    op.create_index("idx_attendance_intern_id", "attendance", ["intern_id"], unique=False)
    op.create_index("idx_attendance_date", "attendance", ["date"], unique=False)
    op.create_index("idx_attendance_status", "attendance", ["status"], unique=False)


def downgrade() -> None:
    op.drop_index("idx_attendance_status", table_name="attendance")
    op.drop_index("idx_attendance_date", table_name="attendance")
    op.drop_index("idx_attendance_intern_id", table_name="attendance")
    op.drop_table("attendance")
