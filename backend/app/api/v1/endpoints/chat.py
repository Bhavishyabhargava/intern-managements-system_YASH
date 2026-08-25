from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.chat import (
    ChatMessageResponse,
    ChatThreadResponse,
    ContactsListResponse,
    SendMessageRequest,
    UnreadChatCountResponse,
)
from app.services.chat_service import ChatService

router = APIRouter()


@router.get(
    "/contacts",
    response_model=ContactsListResponse,
    summary="Get eligible 1-on-1 chat contacts",
    description="Fetch list of contacts available for 1-on-1 chat based on user role (Manager gets interns, Intern gets manager).",
)
def get_contacts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve chat contact cards with last message and unread badge count."""
    return ChatService.get_contacts_for_user(db=db, current_user=current_user)


@router.get(
    "/messages/{other_user_id}",
    response_model=ChatThreadResponse,
    summary="Get chat history with a contact",
    description="Fetch chronological message history between the current user and the specified contact. Auto-marks incoming messages as read.",
)
def get_chat_thread(
    other_user_id: int,
    limit: int = Query(100, ge=1, le=500, description="Max messages to return"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve conversation messages and contact metadata."""
    return ChatService.get_chat_thread(
        db=db,
        current_user=current_user,
        other_user_id=other_user_id,
        limit=limit,
        offset=offset,
    )


@router.post(
    "/send",
    response_model=ChatMessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Send a 1-on-1 direct message",
    description="Send a real-time direct message to an intern or manager.",
)
def send_message(
    payload: SendMessageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Dispatch a new 1-on-1 direct message."""
    return ChatService.send_message(
        db=db,
        sender=current_user,
        receiver_id=payload.receiver_id,
        content=payload.content,
    )


@router.patch(
    "/read/{other_user_id}",
    summary="Mark conversation messages as read",
    description="Mark all unread incoming messages from the specified user as read.",
)
def mark_thread_read(
    other_user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Mark incoming messages from contact as read."""
    updated = ChatService.mark_read(
        db=db,
        current_user=current_user,
        other_user_id=other_user_id,
    )
    return {"message": "Messages marked as read", "updated_count": updated}


@router.get(
    "/unread-count",
    response_model=UnreadChatCountResponse,
    summary="Get total unread chat messages",
    description="Fetch total count of unread incoming chat messages for the logged-in user.",
)
def get_unread_count(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve badge counter for unread messages."""
    return ChatService.get_unread_count(db=db, current_user=current_user)
