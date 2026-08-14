from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.common import PaginatedResponseModel, ResponseModel
from app.schemas.notification import NotificationResponse
from app.services.notification_service import NotificationService

router = APIRouter()


@router.get(
    "",
    response_model=PaginatedResponseModel[NotificationResponse],
    status_code=status.HTTP_200_OK,
    summary="List Notifications API",
    description="List notifications for the logged-in user with pagination and optional is_read filter.",
)
def list_notifications(
    page: int = Query(1, ge=1, description="Page number starting from 1"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    is_read: Optional[bool] = Query(None, description="Filter by read status (True or False)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Route handler for listing user notifications."""
    paginated_notifications = NotificationService.list_user_notifications(
        db=db,
        current_user=current_user,
        page=page,
        page_size=page_size,
        is_read_filter=is_read,
    )

    return PaginatedResponseModel(
        success=True,
        message="Notifications retrieved successfully",
        data=paginated_notifications,
    )


@router.patch(
    "/{notification_id}/read",
    response_model=ResponseModel[NotificationResponse],
    status_code=status.HTTP_200_OK,
    summary="Mark Notification Read API",
    description="Mark a specific notification as read for the logged-in user.",
)
def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Route handler for marking notification as read."""
    notification_response = NotificationService.mark_notification_read(
        db=db,
        current_user=current_user,
        notification_id=notification_id,
    )

    return ResponseModel(
        success=True,
        message="Notification marked as read",
        data=notification_response,
    )
