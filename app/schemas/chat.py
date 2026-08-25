from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class SendMessageRequest(BaseModel):
    """Payload schema to send a 1-on-1 direct message."""

    receiver_id: int = Field(..., description="User ID of the recipient")
    content: str = Field(..., min_length=1, max_length=5000, description="Message text content")


class ChatUserBrief(BaseModel):
    """Brief user identity schema for chat participant."""

    id: int
    full_name: str
    email: str
    role: str
    department: Optional[str] = None
    domain: Optional[str] = None
    college: Optional[str] = None
    avatar_url: Optional[str] = None


class ChatMessageResponse(BaseModel):
    """Schema representing an individual chat message in a conversation thread."""

    id: int
    sender_id: int
    receiver_id: int
    content: str
    is_read: bool
    created_at: datetime
    read_at: Optional[datetime] = None
    sender: Optional[ChatUserBrief] = None
    receiver: Optional[ChatUserBrief] = None
    is_self: bool = False

    class Config:
        from_attributes = True


class ChatContactItem(BaseModel):
    """Contact card schema representing a conversation counterpart (Intern or Manager)."""

    user_id: int
    intern_id: Optional[int] = None
    manager_id: Optional[int] = None
    full_name: str
    email: str
    role: str
    subtitle: Optional[str] = None  # e.g. Domain, Department, or College
    avatar_url: Optional[str] = None
    last_message: Optional[str] = None
    last_message_at: Optional[datetime] = None
    unread_count: int = 0
    is_online: bool = True


class ContactsListResponse(BaseModel):
    """Response containing list of eligible chat contacts."""

    contacts: List[ChatContactItem]
    total_contacts: int


class ChatThreadResponse(BaseModel):
    """Response containing the active chat participant profile and message history."""

    contact: ChatContactItem
    messages: List[ChatMessageResponse]
    total_messages: int


class UnreadChatCountResponse(BaseModel):
    """Response containing total unread messages count for current user."""

    unread_count: int
