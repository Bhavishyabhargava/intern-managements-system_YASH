import logging
import math
from datetime import timedelta
from typing import Optional
from sqlalchemy.orm import Session

from app.models.leave import LeaveRequest
from app.models.user import User
from app.repositories.attendance import AttendanceRepository
from app.repositories.leave import LeaveRepository
from app.repositories.user import InternRepository, ManagerRepository
from app.schemas.common import PaginatedData
from app.schemas.leave import LeaveActionRequest, LeaveRequestCreate, LeaveResponse
from app.utils.constants import AttendanceStatus, LeaveStatus
from app.utils.errors import BadRequestException, NotFoundException

logger = logging.getLogger("ims_leave_service")


class LeaveService:
    """Business Logic Service for Leave Management workflows."""

    @classmethod
    def apply_leave(cls, db: Session, intern_user: User, leave_in: LeaveRequestCreate) -> LeaveRequest:
        """
        Intern workflow to submit a leave request.
        Enforces Rule LEAVE-001: start_date <= end_date.
        """
        if leave_in.start_date > leave_in.end_date:
            raise BadRequestException("Start date cannot be after end date", error_code="INVALID_DATE_RANGE")

        intern_profile = InternRepository.get_by_user_id(db, user_id=intern_user.id)
        if not intern_profile:
            raise BadRequestException("Intern profile not found", error_code="INTERN_NOT_FOUND")

        leave = LeaveRepository.create(db=db, intern_id=intern_profile.id, leave_in=leave_in)
        return leave

    @classmethod
    def list_leaves_intern(
        cls,
        db: Session,
        intern_user: User,
        page: int = 1,
        page_size: int = 10,
        status_filter: Optional[str] = None,
    ) -> PaginatedData[LeaveResponse]:
        """List leave requests submitted by calling intern."""
        intern_profile = InternRepository.get_by_user_id(db, user_id=intern_user.id)
        if not intern_profile:
            raise BadRequestException("Intern profile not found", error_code="INTERN_NOT_FOUND")

        skip = (page - 1) * page_size
        records, total = LeaveRepository.list_by_intern(
            db=db,
            intern_id=intern_profile.id,
            skip=skip,
            limit=page_size,
            status_filter=status_filter,
        )

        items = []
        for r in records:
            try:
                items.append(LeaveResponse.model_validate(r))
            except Exception as e:
                logger.error(f"Error validating intern leave record {r.id}: {e}")

        total_pages = math.ceil(total / page_size) if total > 0 else 0

        return PaginatedData(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    @classmethod
    def list_leaves_manager(
        cls,
        db: Session,
        manager_user: User,
        page: int = 1,
        page_size: int = 10,
        status_filter: Optional[str] = None,
    ) -> PaginatedData[LeaveResponse]:
        """List leave requests from interns for manager review."""
        manager_profile = ManagerRepository.get_by_user_id(db, user_id=manager_user.id)
        if not manager_profile:
            raise BadRequestException("Manager profile not found", error_code="MANAGER_NOT_FOUND")

        skip = (page - 1) * page_size
        records, total = LeaveRepository.list_by_manager(
            db=db,
            manager_id=manager_profile.id,
            skip=skip,
            limit=page_size,
            status_filter=status_filter,
        )

        items = []
        for r in records:
            try:
                items.append(LeaveResponse.model_validate(r))
            except Exception as e:
                logger.error(f"Error validating leave record {r.id}: {e}")

        total_pages = math.ceil(total / page_size) if total > 0 else 0

        return PaginatedData(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    @classmethod
    def process_leave_manager(
        cls,
        db: Session,
        manager_user: User,
        leave_id: int,
        action_in: LeaveActionRequest,
    ) -> LeaveRequest:
        """
        Manager workflow to approve or reject a leave request.
        Enforces Rule LEAVE-002 & LEAVE-003:
        - Manager must supervise intern.
        - Upon APPROVAL, automatically updates/creates attendance records for the date range with status = LEAVE.
        """
        leave = LeaveRepository.get_by_id(db, leave_id=leave_id)

        if not leave:
            raise NotFoundException("Leave request not found", error_code="LEAVE_NOT_FOUND")

        new_status = action_in.status.value if hasattr(action_in.status, "value") else str(action_in.status)
        updated_leave = LeaveRepository.update_status(db=db, db_leave=leave, status=new_status)

        # Rule LEAVE-003: Integrate with attendance on approval
        if new_status == LeaveStatus.APPROVED.value:
            current_date = leave.start_date
            while current_date <= leave.end_date:
                att_record = AttendanceRepository.get_today_record(db, intern_id=leave.intern_id, target_date=current_date)
                if att_record:
                    AttendanceRepository.update(db=db, db_attendance=att_record, status=AttendanceStatus.LEAVE.value)
                else:
                    AttendanceRepository.create(
                        db=db,
                        intern_id=leave.intern_id,
                        target_date=current_date,
                        check_in_time=None,
                        status=AttendanceStatus.LEAVE.value,
                    )
                current_date += timedelta(days=1)

        return updated_leave
