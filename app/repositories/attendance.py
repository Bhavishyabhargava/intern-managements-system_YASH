from datetime import date, time
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from app.models.attendance import Attendance
from app.utils.constants import AttendanceStatus


class AttendanceRepository:
    """Data Access Layer for Attendance entity CRUD operations."""

    @staticmethod
    def get_today_record(db: Session, intern_id: int, target_date: date) -> Optional[Attendance]:
        """Fetch attendance record for an intern on a specific date."""
        return db.query(Attendance).filter(
            Attendance.intern_id == intern_id,
            Attendance.date == target_date,
        ).first()

    @staticmethod
    def create(
        db: Session,
        intern_id: int,
        target_date: date,
        check_in_time: time,
        status: str = AttendanceStatus.HALF_DAY.value,
    ) -> Attendance:
        """Create new Attendance record (check-in)."""
        record = Attendance(
            intern_id=intern_id,
            date=target_date,
            check_in_time=check_in_time,
            status=status,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    @staticmethod
    def update(
        db: Session,
        db_attendance: Attendance,
        check_out_time: Optional[time] = None,
        status: Optional[str] = None,
    ) -> Attendance:
        """Update existing Attendance record (check-out or status recalculation)."""
        if check_out_time is not None:
            db_attendance.check_out_time = check_out_time
        if status is not None:
            db_attendance.status = status

        db.add(db_attendance)
        db.commit()
        db.refresh(db_attendance)
        return db_attendance

    @staticmethod
    def list_by_intern(
        db: Session,
        intern_id: int,
        skip: int = 0,
        limit: int = 10,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> Tuple[List[Attendance], int]:
        """List attendance history for a specific intern with pagination and date filters."""
        query = db.query(Attendance).filter(Attendance.intern_id == intern_id)

        if start_date:
            query = query.filter(Attendance.date >= start_date)
        if end_date:
            query = query.filter(Attendance.date <= end_date)

        total = query.count()
        records = query.order_by(Attendance.date.desc()).offset(skip).limit(limit).all()
        return records, total
