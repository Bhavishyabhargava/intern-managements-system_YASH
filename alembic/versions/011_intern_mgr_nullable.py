"""Make intern manager_id nullable

Revision ID: 011_intern_mgr_nullable
Revises: 010_add_notifications_table
Create Date: 2026-08-14 00:50:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "011_intern_mgr_nullable"
down_revision: Union[str, None] = "010_add_notifications_table"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "interns",
        "manager_id",
        existing_type=sa.Integer(),
        nullable=True,
    )


def downgrade() -> None:
    op.alter_column(
        "interns",
        "manager_id",
        existing_type=sa.Integer(),
        nullable=False,
    )
