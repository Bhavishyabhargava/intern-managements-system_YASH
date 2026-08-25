import logging
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from sqlalchemy import and_, func, or_
from sqlalchemy.orm import Session, joinedload

from app.models.message import ChatMessage
from app.models.user import User

logger = logging.getLogger("ims_chat_repository")


class ChatRepository:
    """Data Access Layer for 1-on-1 ChatMessage entity operations."""

    @staticmethod
    def create_message(
        db: Session,
        sender_id: int,
        receiver_id: int,
        content: str,
    ) -> ChatMessage:
        """Create and commit a new ChatMessage record."""
        message = ChatMessage(
            sender_id=sender_id,
            receiver_id=receiver_id,
            content=content.strip(),
            is_read=False,
            created_at=datetime.utcnow(),
        )
        db.add(message)
        db.commit()
        db.refresh(message)
        return message

    @staticmethod
    def get_conversation_messages(
        db: Session,
        user_a_id: int,
        user_b_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> Tuple[List[ChatMessage], int]:
        """
        Fetch chronological message thread between user_a and user_b.
        Returns messages ordered by created_at ASC.
        """
        condition = or_(
            and_(ChatMessage.sender_id == user_a_id, ChatMessage.receiver_id == user_b_id),
            and_(ChatMessage.sender_id == user_b_id, ChatMessage.receiver_id == user_a_id),
        )

        total = db.query(func.count(ChatMessage.id)).filter(condition).scalar() or 0

        messages = (
            db.query(ChatMessage)
            .options(joinedload(ChatMessage.sender), joinedload(ChatMessage.receiver))
            .filter(condition)
            .order_by(ChatMessage.created_at.asc())
            .offset(offset)
            .limit(limit)
            .all()
        )

        return messages, total

    @staticmethod
    def mark_thread_as_read(
        db: Session,
        current_user_id: int,
        sender_id: int,
    ) -> int:
        """
        Mark all unread messages sent by sender_id to current_user_id as read.
        Returns the number of updated records.
        """
        now = datetime.utcnow()
        updated = (
            db.query(ChatMessage)
            .filter(
                ChatMessage.receiver_id == current_user_id,
                ChatMessage.sender_id == sender_id,
                ChatMessage.is_read == False,
            )
            .update(
                {"is_read": True, "read_at": now},
                synchronize_session=False,
            )
        )
        if updated > 0:
            db.commit()
        return updated

    @staticmethod
    def get_total_unread_count(db: Session, user_id: int) -> int:
        """Get total number of unread incoming messages for a user."""
        return (
            db.query(func.count(ChatMessage.id))
            .filter(ChatMessage.receiver_id == user_id, ChatMessage.is_read == False)
            .scalar()
            or 0
        )

    @staticmethod
    def get_contacts_summary(
        db: Session,
        current_user_id: int,
        contact_user_ids: List[int],
    ) -> Dict[int, Dict]:
        """
        For a given list of contact user IDs, fetch:
        - The most recent message content & timestamp
        - The count of unread messages sent to current_user_id
        """
        if not contact_user_ids:
            return {}

        summary: Dict[int, Dict] = {
            cid: {"last_message": None, "last_message_at": None, "unread_count": 0}
            for cid in contact_user_ids
        }

        # 1. Unread counts per contact
        unread_rows = (
            db.query(ChatMessage.sender_id, func.count(ChatMessage.id))
            .filter(
                ChatMessage.receiver_id == current_user_id,
                ChatMessage.sender_id.in_(contact_user_ids),
                ChatMessage.is_read == False,
            )
            .group_by(ChatMessage.sender_id)
            .all()
        )
        for sender_id, count in unread_rows:
            if sender_id in summary:
                summary[sender_id]["unread_count"] = count

        # 2. Latest message per contact
        for cid in contact_user_ids:
            latest = (
                db.query(ChatMessage)
                .filter(
                    or_(
                        and_(ChatMessage.sender_id == current_user_id, ChatMessage.receiver_id == cid),
                        and_(ChatMessage.sender_id == cid, ChatMessage.receiver_id == current_user_id),
                    )
                )
                .order_by(ChatMessage.created_at.desc())
                .first()
            )
            if latest:
                summary[cid]["last_message"] = latest.content
                summary[cid]["last_message_at"] = latest.created_at

        return summary
