from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from app.models.leave import LeaveRequest
from app.models.user import Intern
from app.schemas.leave import LeaveRequestCreate


class LeaveRepository:
    """Data Access Layer for LeaveRequest entity CRUD operations."""

    @staticmethod
    def create(db: Session, intern_id: int, leave_in: LeaveRequestCreate) -> LeaveRequest:
        """Create a new LeaveRequest record in database."""
        db_leave = LeaveRequest(
            intern_id=intern_id,
            start_date=leave_in.start_date,
            end_date=leave_in.end_date,
            reason=leave_in.reason.strip(),
        )
        db.add(db_leave)
        db.commit()
        db.refresh(db_leave)
        return db_leave

    @staticmethod
    def get_by_id(db: Session, leave_id: int) -> Optional[LeaveRequest]:
        """Fetch LeaveRequest record by primary key ID."""
        return db.query(LeaveRequest).filter(LeaveRequest.id == leave_id).first()

    @staticmethod
    def list_by_intern(
        db: Session,
        intern_id: int,
        skip: int = 0,
        limit: int = 10,
        status_filter: Optional[str] = None,
    ) -> Tuple[List[LeaveRequest], int]:
        """List leave requests submitted by a specific intern."""
        query = db.query(LeaveRequest).filter(LeaveRequest.intern_id == intern_id)

        if status_filter:
            query = query.filter(LeaveRequest.status == status_filter)

        total = query.count()
        records = query.order_by(LeaveRequest.created_at.desc()).offset(skip).limit(limit).all()
        return records, total

    @staticmethod
    def list_by_manager(
        db: Session,
        manager_id: int,
        skip: int = 0,
        limit: int = 10,
        status_filter: Optional[str] = None,
    ) -> Tuple[List[LeaveRequest], int]:
        """List leave requests from interns assigned under a specific manager or unassigned."""
        query = db.query(LeaveRequest).join(Intern, LeaveRequest.intern_id == Intern.id).filter(
            (Intern.manager_id == manager_id) | (Intern.manager_id == None)
        )

        if status_filter:
            query = query.filter(LeaveRequest.status == status_filter)

        total = query.count()
        records = query.order_by(LeaveRequest.created_at.desc()).offset(skip).limit(limit).all()
        return records, total

    @staticmethod
    def update_status(db: Session, db_leave: LeaveRequest, status: str) -> LeaveRequest:
        """Update leave request status (APPROVED or REJECTED)."""
        db_leave.status = status
        db.add(db_leave)
        db.commit()
        db.refresh(db_leave)
        return db_leave
