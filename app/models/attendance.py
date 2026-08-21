from datetime import datetime
from sqlalchemy import Column, Date, DateTime, ForeignKey, Index, Integer, String, Time, UniqueConstraint
from sqlalchemy.orm import backref, relationship
from app.database.base import Base
from app.utils.constants import AttendanceStatus


class Attendance(Base):
    """
    Attendance SQLAlchemy ORM model for daily intern check-in and check-out tracking with network verification.
    
    Relationships:
    - N:1 with Intern model (intern_id, ON DELETE CASCADE)
    """

    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    intern_id = Column(
        Integer,
        ForeignKey("interns.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    date = Column(Date, nullable=False, index=True)
    check_in_time = Column(Time, nullable=True)
    check_out_time = Column(Time, nullable=True)
    status = Column(String(50), nullable=False, default=AttendanceStatus.ABSENT.value, index=True)
    network_name = Column(String(100), nullable=True)
    client_ip = Column(String(50), nullable=True)
    total_working_minutes = Column(Integer, nullable=True, default=0)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    intern = relationship("Intern", backref=backref("attendance_records", cascade="all, delete-orphan"))

    __table_args__ = (
        Index("idx_attendance_intern_id", "intern_id"),
        Index("idx_attendance_date", "date"),
        Index("idx_attendance_status", "status"),
        UniqueConstraint("intern_id", "date", name="uq_attendance_intern_date"),
    )

    def __repr__(self) -> str:
        return f"<Attendance(id={self.id}, intern_id={self.intern_id}, date={self.date}, status='{self.status}', network='{self.network_name}')>"
