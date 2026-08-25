"""Create users table

Revision ID: 001_create_users_table
Revises: 
Create Date: 2026-08-14 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "001_create_users_table"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=50), nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
        sa.CheckConstraint("role IN ('ADMIN', 'MANAGER', 'INTERN')", name="chk_user_role"),
    )
    op.create_index("idx_email", "users", ["email"], unique=True)
    op.create_index("idx_role", "users", ["role"], unique=False)
    op.create_index("idx_is_active", "users", ["is_active"], unique=False)


def downgrade() -> None:
    op.drop_index("idx_is_active", table_name="users")
    op.drop_index("idx_role", table_name="users")
    op.drop_index("idx_email", table_name="users")
    op.drop_table("users")
