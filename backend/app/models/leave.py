from datetime import datetime
from sqlalchemy import Column, Date, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import backref, relationship
from app.database.base import Base
from app.utils.constants import LeaveStatus


class LeaveRequest(Base):
    """
    LeaveRequest SQLAlchemy ORM model for intern leave applications and manager approval/rejection workflow.
    
    Relationships:
    - N:1 with Intern model (intern_id, ON DELETE CASCADE)
    """

    __tablename__ = "leave_requests"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    intern_id = Column(
        Integer,
        ForeignKey("interns.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    reason = Column(Text, nullable=False)
    status = Column(String(50), nullable=False, default=LeaveStatus.PENDING.value, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    intern = relationship("Intern", backref=backref("leave_requests", cascade="all, delete-orphan"))

    __table_args__ = (
        Index("idx_leave_intern_id", "intern_id"),
        Index("idx_leave_status", "status"),
    )

    def __repr__(self) -> str:
        return f"<LeaveRequest(id={self.id}, intern_id={self.intern_id}, status='{self.status}', start_date={self.start_date}, end_date={self.end_date})>"
