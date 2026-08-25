"""Add chat messages table for 1-on-1 direct communication

Revision ID: 012_add_chat_messages_table
Revises: 011_dummy_ignore
Create Date: 2026-08-25 11:20:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "012_add_chat_messages_table"
down_revision: Union[str, None] = "011_dummy_ignore"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "chat_messages",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("sender_id", sa.Integer(), nullable=False),
        sa.Column("receiver_id", sa.Integer(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("is_read", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("read_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(
            ["sender_id"],
            ["users.id"],
            name="fk_chat_messages_sender_id_users",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["receiver_id"],
            ["users.id"],
            name="fk_chat_messages_receiver_id_users",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_chat_messages"),
    )
    op.create_index("idx_chat_sender_id", "chat_messages", ["sender_id"])
    op.create_index("idx_chat_receiver_id", "chat_messages", ["receiver_id"])
    op.create_index("idx_chat_sender_receiver", "chat_messages", ["sender_id", "receiver_id"])
    op.create_index("idx_chat_receiver_unread", "chat_messages", ["receiver_id", "is_read"])
    op.create_index("idx_chat_created_at", "chat_messages", ["created_at"])


def downgrade() -> None:
    op.drop_index("idx_chat_created_at", table_name="chat_messages")
    op.drop_index("idx_chat_receiver_unread", table_name="chat_messages")
    op.drop_index("idx_chat_sender_receiver", table_name="chat_messages")
    op.drop_index("idx_chat_receiver_id", table_name="chat_messages")
    op.drop_index("idx_chat_sender_id", table_name="chat_messages")
    op.drop_table("chat_messages")
