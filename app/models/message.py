from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Index, Integer, Text
from sqlalchemy.orm import relationship

from app.database.base import Base


class ChatMessage(Base):
    """
    SQLAlchemy ORM Model representing 1-on-1 direct chat messages
    between Managers and Interns.
    """

    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    sender_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    receiver_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    content = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    read_at = Column(DateTime, nullable=True)

    # Relationships
    sender = relationship(
        "User",
        foreign_keys=[sender_id],
        backref="sent_messages",
        lazy="joined",
    )
    receiver = relationship(
        "User",
        foreign_keys=[receiver_id],
        backref="received_messages",
        lazy="joined",
    )

    __table_args__ = (
        Index("idx_chat_sender_receiver", "sender_id", "receiver_id"),
        Index("idx_chat_receiver_unread", "receiver_id", "is_read"),
        Index("idx_chat_created_at", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<ChatMessage(id={self.id}, sender_id={self.sender_id}, receiver_id={self.receiver_id}, is_read={self.is_read})>"
