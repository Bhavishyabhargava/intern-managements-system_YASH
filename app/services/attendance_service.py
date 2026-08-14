import math
from datetime import date, datetime
from typing import Optional
from sqlalchemy.orm import Session

from app.models.attendance import Attendance
from app.models.user import User
from app.repositories.attendance import AttendanceRepository
from app.repositories.user import InternRepository, ManagerRepository
from app.schemas.attendance import AttendanceResponse
from app.schemas.common import PaginatedData
from app.utils.constants import AttendanceStatus
from app.utils.errors import BadRequestException, NotFoundException


class AttendanceService:
    """Business Logic Service for Attendance System workflows."""

    @classmethod
    def mark_attendance(cls, db: Session, intern_user: User, action: str) -> Attendance:
        """
        Intern workflow to mark daily check-in or check-out.
        Enforces Rule ATT-001, ATT-002, ATT-003:
        - Check-in: Sets check_in_time, status = HALF_DAY. Blocks duplicate check-in.
        - Check-out: Requires prior check-in, sets check_out_time, status = PRESENT. Blocks duplicate check-out.
        """
        intern_profile = InternRepository.get_by_user_id(db, user_id=intern_user.id)
        if not intern_profile:
            raise BadRequestException("Intern profile not found", error_code="INTERN_NOT_FOUND")

        today_date = datetime.utcnow().date()
        now_time = datetime.utcnow().time()

        record = AttendanceRepository.get_today_record(db, intern_id=intern_profile.id, target_date=today_date)

        if action == "check_in":
            if record and record.check_in_time is not None:
                raise BadRequestException("Already checked in today", error_code="DUPLICATE_CHECK_IN")

            if record:
                # Update existing record if created previously
                updated_record = AttendanceRepository.update(
                    db=db,
                    db_attendance=record,
                    check_out_time=None,
                    status=AttendanceStatus.HALF_DAY.value,
                )
                record.check_in_time = now_time
                db.commit()
                db.refresh(updated_record)
                return updated_record
            else:
                return AttendanceRepository.create(
                    db=db,
                    intern_id=intern_profile.id,
                    target_date=today_date,
                    check_in_time=now_time,
                    status=AttendanceStatus.HALF_DAY.value,
                )

        elif action == "check_out":
            if not record or record.check_in_time is None:
                raise BadRequestException("Must check in first before checking out", error_code="CHECK_IN_REQUIRED")

            if record.check_out_time is not None:
                raise BadRequestException("Already checked out today", error_code="DUPLICATE_CHECK_OUT")

            return AttendanceRepository.update(
                db=db,
                db_attendance=record,
                check_out_time=now_time,
                status=AttendanceStatus.PRESENT.value,
            )

        raise BadRequestException("Invalid attendance action", error_code="INVALID_ACTION")

    @classmethod
    def get_intern_attendance_history(
        cls,
        db: Session,
        intern_user: User,
        page: int = 1,
        page_size: int = 10,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> PaginatedData[AttendanceResponse]:
        """Fetch attendance history for calling intern."""
        intern_profile = InternRepository.get_by_user_id(db, user_id=intern_user.id)
        if not intern_profile:
            raise BadRequestException("Intern profile not found", error_code="INTERN_NOT_FOUND")

        skip = (page - 1) * page_size
        records, total = AttendanceRepository.list_by_intern(
            db=db,
            intern_id=intern_profile.id,
            skip=skip,
            limit=page_size,
            start_date=start_date,
            end_date=end_date,
        )

        items = [AttendanceResponse.model_validate(r) for r in records]
        total_pages = math.ceil(total / page_size) if total > 0 else 0

        return PaginatedData(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    @classmethod
    def get_manager_intern_attendance(
        cls,
        db: Session,
        manager_user: User,
        intern_id: int,
        page: int = 1,
        page_size: int = 10,
    ) -> PaginatedData[AttendanceResponse]:
        """Fetch attendance history for an assigned intern under manager supervision."""
        manager_profile = ManagerRepository.get_by_user_id(db, user_id=manager_user.id)
        intern = InternRepository.get_by_id(db, intern_id=intern_id)

        if not intern or (manager_profile and intern.manager_id != manager_profile.id):
            raise NotFoundException("Intern not found or not under your supervision", error_code="INTERN_NOT_FOUND")

        skip = (page - 1) * page_size
        records, total = AttendanceRepository.list_by_intern(
            db=db,
            intern_id=intern.id,
            skip=skip,
            limit=page_size,
        )

        items = [AttendanceResponse.model_validate(r) for r in records]
        total_pages = math.ceil(total / page_size) if total > 0 else 0

        return PaginatedData(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )
