from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_intern, get_current_manager, get_current_user, get_db
from app.models.user import User
from app.schemas.daily_log import (
    DailyLogCreateRequest,
    DailyLogListResponse,
    DailyLogResponse,
    DailyLogReviewRequest,
    DailyLogStatsResponse,
)
from app.services.daily_log_service import DailyLogService

router = APIRouter()


# ---------------------------------------------------------------------------
# INTERN ENDPOINTS
# ---------------------------------------------------------------------------

@router.post(
    "",
    response_model=DailyLogResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit or update a daily task log",
    description="Intern workflow to log daily completed work, hours, planned tasks, and blockers.",
)
def submit_daily_log(
    payload: DailyLogCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_intern),
):
    """Submit or update a daily task log."""
    return DailyLogService.submit_or_update_daily_log(
        db=db,
        intern_user=current_user,
        payload=payload,
    )


@router.get(
    "/my",
    response_model=DailyLogListResponse,
    summary="List intern daily task logs",
    description="Fetch paginated list of daily task logs submitted by the logged-in intern.",
)
def get_my_daily_logs(
    status: Optional[str] = Query(None, description="Filter by status: ALL, PENDING, ACCEPTED, DECLINED"),
    start_date: Optional[date] = Query(None, description="Start date filter"),
    end_date: Optional[date] = Query(None, description="End date filter"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_intern),
):
    """List historical daily logs for the current intern."""
    return DailyLogService.get_intern_logs(
        db=db,
        intern_user=current_user,
        status=status,
        start_date=start_date,
        end_date=end_date,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/my/stats",
    response_model=DailyLogStatsResponse,
    summary="Get intern daily log summary statistics",
    description="Aggregate metrics on submitted logs, total hours, accepted vs pending count.",
)
def get_my_daily_log_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_intern),
):
    """Fetch personal log statistics for intern dashboard."""
    return DailyLogService.get_intern_stats(db=db, intern_user=current_user)


@router.get(
    "/my/{log_date}",
    response_model=Optional[DailyLogResponse],
    summary="Get daily task log for a specific date",
    description="Fetch an intern's daily task log for a given calendar date.",
)
def get_my_daily_log_by_date(
    log_date: date,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_intern),
):
    """Retrieve daily log for prefilling the editor on a selected date."""
    return DailyLogService.get_intern_log_by_date(
        db=db,
        intern_user=current_user,
        log_date=log_date,
    )


# ---------------------------------------------------------------------------
# MANAGER ENDPOINTS
# ---------------------------------------------------------------------------

@router.get(
    "/manager/list",
    response_model=DailyLogListResponse,
    summary="List supervised interns' daily task logs",
    description="Manager workflow to list and filter daily task logs submitted by team interns.",
)
def list_manager_daily_logs(
    status: Optional[str] = Query(None, description="Filter by status: ALL, PENDING, ACCEPTED, DECLINED"),
    intern_id: Optional[int] = Query(None, description="Filter by specific intern ID"),
    start_date: Optional[date] = Query(None, description="Start date filter"),
    end_date: Optional[date] = Query(None, description="End date filter"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_manager),
):
    """List supervised interns' daily logs."""
    return DailyLogService.list_manager_logs(
        db=db,
        manager_user=current_user,
        status=status,
        intern_id=intern_id,
        start_date=start_date,
        end_date=end_date,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/manager/stats",
    response_model=DailyLogStatsResponse,
    summary="Get manager daily log review statistics",
    description="Summary of pending reviews, accepted, and declined logs across all supervised interns.",
)
def get_manager_daily_log_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_manager),
):
    """Fetch manager review metrics."""
    return DailyLogService.get_manager_stats(db=db, manager_user=current_user)


@router.patch(
    "/manager/{log_id}/review",
    response_model=DailyLogResponse,
    summary="Accept or decline an intern's daily task log",
    description="Manager workflow to review a daily log, mark it ACCEPTED or DECLINED, and provide constructive feedback.",
)
def review_daily_log(
    log_id: int,
    payload: DailyLogReviewRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_manager),
):
    """Accept or decline an intern's daily task log."""
    return DailyLogService.review_daily_log(
        db=db,
        manager_user=current_user,
        log_id=log_id,
        status=payload.status,
        feedback=payload.feedback,
    )
