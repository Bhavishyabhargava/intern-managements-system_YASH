"""Dummy Migration

Revision ID: 011_dummy_ignore
Revises: 011_intern_mgr_nullable
Create Date: 2026-08-14 00:55:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "011_dummy_ignore"
down_revision: Union[str, None] = "011_intern_mgr_nullable"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
