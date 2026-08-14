from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_admin, get_db
from app.models.user import User
from app.schemas.activity_log import ActivityLogResponse
from app.schemas.common import PaginatedResponseModel, ResponseModel
from app.schemas.dashboard import AdminDashboardResponse
from app.schemas.user import ManagerCreate, ManagerDetailResponse, ManagerListItemResponse, ManagerResponse
from app.services.activity_log_service import ActivityLogService
from app.services.admin_service import AdminService
from app.services.dashboard_service import DashboardService

router = APIRouter()


@router.get(
    "/dashboard",
    response_model=ResponseModel[AdminDashboardResponse],
    status_code=status.HTTP_200_OK,
    summary="Admin System Dashboard API",
    description="Fetch system-wide aggregate statistics for platform administration.",
)
def get_admin_dashboard(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    """Admin route handler for platform dashboard metrics."""
    dashboard_data = DashboardService.get_admin_dashboard(db=db)

    return ResponseModel(
        success=True,
        message="Admin dashboard statistics retrieved successfully",
        data=dashboard_data,
    )


@router.get(
    "/audit-logs",
    response_model=PaginatedResponseModel[ActivityLogResponse],
    status_code=status.HTTP_200_OK,
    summary="Admin View Audit Logs API",
    description="List platform activity audit trail logs with pagination and filters for user_id, action, entity_type, and date range.",
)
def get_audit_logs(
    page: int = Query(1, ge=1, description="Page number starting from 1"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    user_id: Optional[int] = Query(None, description="Filter by target User ID"),
    action: Optional[str] = Query(None, description="Filter by activity action name"),
    entity_type: Optional[str] = Query(None, description="Filter by target entity type"),
    start_date: Optional[date] = Query(None, description="Filter from start date"),
    end_date: Optional[date] = Query(None, description="Filter up to end date"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    """Admin route handler for viewing system audit logs."""
    paginated_logs = ActivityLogService.get_audit_logs(
        db=db,
        page=page,
        page_size=page_size,
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        start_date=start_date,
        end_date=end_date,
    )

    return PaginatedResponseModel(
        success=True,
        message="Audit logs retrieved successfully",
        data=paginated_logs,
    )


@router.post(
    "/managers",
    response_model=ResponseModel[ManagerResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Admin Create Manager API",
    description="""
    Create a new Manager profile account.
    
    Validation & Authorization:
    - Protected by `get_current_admin` (Admin role required).
    - Email must be unique across system.
    - Creates User record with `role=MANAGER` and `is_active=False` (requires admin activation).
    """,
)
def create_manager(
    manager_in: ManagerCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    """Admin route handler for manager creation."""
    created_manager = AdminService.create_manager(db=db, manager_in=manager_in)
    manager_response = ManagerResponse.model_validate(created_manager)

    return ResponseModel(
        success=True,
        message="Manager created successfully",
        data=manager_response,
    )


@router.get(
    "/managers",
    response_model=PaginatedResponseModel[ManagerListItemResponse],
    status_code=status.HTTP_200_OK,
    summary="Admin List Managers API",
    description="List all managers with pagination, active status filtering, keyword search, and intern counts.",
)
def list_managers(
    page: int = Query(1, ge=1, description="Page number starting from 1"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    is_active: Optional[bool] = Query(None, description="Filter by user active status"),
    search: Optional[str] = Query(None, description="Search keyword for name, email, or department"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    """Admin route handler for listing managers."""
    paginated_managers = AdminService.list_managers(
        db=db,
        page=page,
        page_size=page_size,
        is_active=is_active,
        search=search,
    )

    return PaginatedResponseModel(
        success=True,
        message="Managers retrieved successfully",
        data=paginated_managers,
    )


@router.get(
    "/managers/{manager_id}",
    response_model=ResponseModel[ManagerDetailResponse],
    status_code=status.HTTP_200_OK,
    summary="Admin Get Manager Details API",
    description="Get detailed profile information about a specific manager, including assigned interns and summary metrics.",
)
def get_manager_detail(
    manager_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    """Admin route handler for manager details."""
    manager_detail = AdminService.get_manager_detail(db=db, manager_id=manager_id)

    return ResponseModel(
        success=True,
        message="Manager details retrieved successfully",
        data=manager_detail,
    )


@router.patch(
    "/managers/{manager_id}/activate",
    response_model=ResponseModel[ManagerResponse],
    status_code=status.HTTP_200_OK,
    summary="Admin Activate Manager API",
    description="Activate an inactive manager account, granting login authorization.",
)
def activate_manager(
    manager_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    """Admin route handler for manager activation."""
    activated_manager = AdminService.activate_manager(db=db, manager_id=manager_id)
    manager_response = ManagerResponse.model_validate(activated_manager)

    return ResponseModel(
        success=True,
        message="Manager activated successfully",
        data=manager_response,
    )


@router.patch(
    "/managers/{manager_id}/deactivate",
    response_model=ResponseModel[ManagerResponse],
    status_code=status.HTTP_200_OK,
    summary="Admin Deactivate Manager API",
    description="Deactivate an active manager account, revoking login authorization.",
)
def deactivate_manager(
    manager_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    """Admin route handler for manager deactivation."""
    deactivated_manager = AdminService.deactivate_manager(db=db, manager_id=manager_id)
    manager_response = ManagerResponse.model_validate(deactivated_manager)

    return ResponseModel(
        success=True,
        message="Manager deactivated successfully",
        data=manager_response,
    )
