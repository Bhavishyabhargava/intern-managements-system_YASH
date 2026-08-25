import logging
from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.message import ChatMessage
from app.models.user import Intern, Manager, User
from app.repositories.chat_repository import ChatRepository
from app.repositories.user import InternRepository, ManagerRepository, UserRepository
from app.schemas.chat import (
    ChatContactItem,
    ChatMessageResponse,
    ChatThreadResponse,
    ChatUserBrief,
    ContactsListResponse,
    UnreadChatCountResponse,
)
from app.services.notification_service import NotificationService
from app.utils.constants import NotificationType, UserRole
from app.utils.errors import BadRequestException, ForbiddenException, NotFoundException

logger = logging.getLogger("ims_chat_service")


class ChatService:
    """Business Logic Service for 1-on-1 Direct Messaging between Managers and Interns."""

    @classmethod
    def get_contacts_for_user(cls, db: Session, current_user: User) -> ContactsListResponse:
        """
        Fetch eligible 1-on-1 chat contacts based on user role:
        - Manager: Lists all assigned/supervised Interns.
        - Intern: Lists their assigned Manager (or active managers).
        - Admin: Can view all managers and interns.
        """
        contact_items: List[ChatContactItem] = []
        target_user_ids: List[int] = []

        if current_user.role == UserRole.MANAGER.value:
            manager_profile = ManagerRepository.get_by_user_id(db, user_id=current_user.id)
            if manager_profile:
                # Fetch interns assigned to this manager
                interns = (
                    db.query(Intern)
                    .filter(Intern.manager_id == manager_profile.id)
                    .all()
                )
                # If no direct interns assigned, allow all interns for seamless communication
                if not interns:
                    interns = db.query(Intern).all()

                for intern in interns:
                    if intern.user and intern.user.id != current_user.id:
                        target_user_ids.append(intern.user.id)
                        subtitle_parts = []
                        if intern.major:
                            subtitle_parts.append(intern.major)
                        if intern.college:
                            subtitle_parts.append(intern.college)
                        subtitle = " • ".join(subtitle_parts) if subtitle_parts else "Intern"

                        contact_items.append(
                            ChatContactItem(
                                user_id=intern.user.id,
                                intern_id=intern.id,
                                full_name=intern.user.full_name,
                                email=intern.user.email,
                                role=intern.user.role,
                                subtitle=subtitle,
                                avatar_url=intern.avatar_url,
                                is_online=intern.user.is_active,
                            )
                        )

        elif current_user.role == UserRole.INTERN.value:
            intern_profile = InternRepository.get_by_user_id(db, user_id=current_user.id)
            managers: List[Manager] = []
            if intern_profile and intern_profile.manager:
                managers = [intern_profile.manager]
            else:
                # Fallback: get all active managers
                managers = db.query(Manager).all()

            for mgr in managers:
                if mgr.user and mgr.user.id != current_user.id:
                    target_user_ids.append(mgr.user.id)
                    subtitle = mgr.department or "Department Manager"
                    contact_items.append(
                        ChatContactItem(
                            user_id=mgr.user.id,
                            manager_id=mgr.id,
                            full_name=mgr.user.full_name,
                            email=mgr.user.email,
                            role=mgr.user.role,
                            subtitle=subtitle,
                            is_online=mgr.user.is_active,
                        )
                    )

        elif current_user.role == UserRole.ADMIN.value:
            # Admin can chat with any manager or intern
            users = db.query(User).filter(User.id != current_user.id, User.is_active == True).all()
            for u in users:
                target_user_ids.append(u.id)
                contact_items.append(
                    ChatContactItem(
                        user_id=u.id,
                        full_name=u.full_name,
                        email=u.email,
                        role=u.role,
                        subtitle=u.role.title(),
                        is_online=u.is_active,
                    )
                )

        # Enrich contacts with last message and unread counts
        if target_user_ids:
            summary = ChatRepository.get_contacts_summary(
                db=db,
                current_user_id=current_user.id,
                contact_user_ids=target_user_ids,
            )
            for item in contact_items:
                if item.user_id in summary:
                    item.last_message = summary[item.user_id]["last_message"]
                    item.last_message_at = summary[item.user_id]["last_message_at"]
                    item.unread_count = summary[item.user_id]["unread_count"]

        # Sort: contacts with latest messages first, then unread, then full_name
        contact_items.sort(
            key=lambda x: (
                x.last_message_at is not None,
                x.last_message_at or datetime.min,
                x.unread_count > 0,
                x.full_name,
            ),
            reverse=True,
        )

        return ContactsListResponse(
            contacts=contact_items,
            total_contacts=len(contact_items),
        )

    @classmethod
    def send_message(
        cls,
        db: Session,
        sender: User,
        receiver_id: int,
        content: str,
    ) -> ChatMessageResponse:
        """Send a 1-on-1 direct message from sender to receiver."""
        clean_content = content.strip()
        if not clean_content:
            raise BadRequestException("Message content cannot be empty", error_code="EMPTY_MESSAGE")

        if sender.id == receiver_id:
            raise BadRequestException("Cannot send message to yourself", error_code="SELF_MESSAGING")

        receiver = UserRepository.get_by_id(db, user_id=receiver_id)
        if not receiver:
            raise NotFoundException("Recipient user not found", error_code="RECIPIENT_NOT_FOUND")

        # Create message record
        msg = ChatRepository.create_message(
            db=db,
            sender_id=sender.id,
            receiver_id=receiver_id,
            content=clean_content,
        )

        # Send in-app notification to recipient
        try:
            preview = clean_content[:60] + ("..." if len(clean_content) > 60 else "")
            NotificationService.create_notification(
                db=db,
                user_id=receiver.id,
                title=f"New Message from {sender.full_name}",
                message=preview,
                notification_type=NotificationType.SYSTEM,
                link="/manager/chat" if receiver.role == UserRole.MANAGER.value else "/intern/chat",
            )
        except Exception as e:
            logger.warning(f"Failed to create chat notification: {e}")

        return cls._to_message_response(msg, current_user_id=sender.id)

    @classmethod
    def get_chat_thread(
        cls,
        db: Session,
        current_user: User,
        other_user_id: int,
        limit: int = 100,
        offset: int = 0,
    ) -> ChatThreadResponse:
        """Fetch full chronological message history with a contact and mark unread messages as read."""
        other_user = UserRepository.get_by_id(db, user_id=other_user_id)
        if not other_user:
            raise NotFoundException("Contact user not found", error_code="CONTACT_NOT_FOUND")

        # Auto-mark all incoming messages from other_user as read
        ChatRepository.mark_thread_as_read(
            db=db,
            current_user_id=current_user.id,
            sender_id=other_user_id,
        )

        messages, total = ChatRepository.get_conversation_messages(
            db=db,
            user_a_id=current_user.id,
            user_b_id=other_user_id,
            limit=limit,
            offset=offset,
        )

        # Build contact card
        subtitle = other_user.role.title()
        intern_id = None
        manager_id = None
        avatar_url = None

        if other_user.role == UserRole.INTERN.value and other_user.intern_profile:
            intern_id = other_user.intern_profile.id
            avatar_url = other_user.intern_profile.avatar_url
            parts = []
            if other_user.intern_profile.major:
                parts.append(other_user.intern_profile.major)
            if other_user.intern_profile.college:
                parts.append(other_user.intern_profile.college)
            if parts:
                subtitle = " • ".join(parts)
        elif other_user.role == UserRole.MANAGER.value and other_user.manager_profile:
            manager_id = other_user.manager_profile.id
            if other_user.manager_profile.department:
                subtitle = other_user.manager_profile.department

        contact_card = ChatContactItem(
            user_id=other_user.id,
            intern_id=intern_id,
            manager_id=manager_id,
            full_name=other_user.full_name,
            email=other_user.email,
            role=other_user.role,
            subtitle=subtitle,
            avatar_url=avatar_url,
            is_online=other_user.is_active,
            unread_count=0,
        )

        message_responses = [
            cls._to_message_response(m, current_user_id=current_user.id)
            for m in messages
        ]

        return ChatThreadResponse(
            contact=contact_card,
            messages=message_responses,
            total_messages=total,
        )

    @classmethod
    def mark_read(
        cls,
        db: Session,
        current_user: User,
        other_user_id: int,
    ) -> int:
        """Explicitly mark all messages from other_user_id as read."""
        return ChatRepository.mark_thread_as_read(
            db=db,
            current_user_id=current_user.id,
            sender_id=other_user_id,
        )

    @classmethod
    def get_unread_count(cls, db: Session, current_user: User) -> UnreadChatCountResponse:
        """Get total number of unread chat messages for current user."""
        count = ChatRepository.get_total_unread_count(db=db, user_id=current_user.id)
        return UnreadChatCountResponse(unread_count=count)

    @staticmethod
    def _to_message_response(msg: ChatMessage, current_user_id: int) -> ChatMessageResponse:
        """Helper to transform ChatMessage model to Pydantic ChatMessageResponse."""
        sender_brief = None
        if msg.sender:
            sender_brief = ChatUserBrief(
                id=msg.sender.id,
                full_name=msg.sender.full_name,
                email=msg.sender.email,
                role=msg.sender.role,
            )

        receiver_brief = None
        if msg.receiver:
            receiver_brief = ChatUserBrief(
                id=msg.receiver.id,
                full_name=msg.receiver.full_name,
                email=msg.receiver.email,
                role=msg.receiver.role,
            )

        return ChatMessageResponse(
            id=msg.id,
            sender_id=msg.sender_id,
            receiver_id=msg.receiver_id,
            content=msg.content,
            is_read=msg.is_read,
            created_at=msg.created_at,
            read_at=msg.read_at,
            sender=sender_brief,
            receiver=receiver_brief,
            is_self=(msg.sender_id == current_user_id),
        )
