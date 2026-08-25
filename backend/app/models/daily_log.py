from datetime import datetime, date
from sqlalchemy import (
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database.base import Base


class DailyTaskLog(Base):
    """
    SQLAlchemy ORM Model representing an Intern's Daily Work/Task Log.
    Managers review, accept, or decline each log with feedback.
    """

    __tablename__ = "daily_task_logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    intern_id = Column(
        Integer,
        ForeignKey("interns.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    log_date = Column(Date, nullable=False, index=True)
    title = Column(String(255), nullable=False)
    tasks_completed = Column(Text, nullable=False)
    tasks_planned = Column(Text, nullable=True)
    challenges_blockers = Column(Text, nullable=True)
    hours_spent = Column(Float, default=8.0, nullable=False)
    link_url = Column(String(500), nullable=True)

    # Status: PENDING, ACCEPTED, DECLINED
    status = Column(String(50), default="PENDING", nullable=False, index=True)
    manager_feedback = Column(Text, nullable=True)

    reviewed_by_id = Column(
        Integer,
        ForeignKey("managers.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    reviewed_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Unidirectional relationships to avoid circular recursion
    intern = relationship(
        "Intern",
        foreign_keys=[intern_id],
        lazy="joined",
    )
    reviewed_by = relationship(
        "Manager",
        foreign_keys=[reviewed_by_id],
        lazy="joined",
    )

    __table_args__ = (
        UniqueConstraint("intern_id", "log_date", name="uq_intern_daily_log_date"),
        Index("idx_daily_log_intern_date", "intern_id", "log_date"),
        Index("idx_daily_log_status", "status"),
        Index("idx_daily_log_created_at", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<DailyTaskLog(id={self.id}, intern_id={self.intern_id}, date={self.log_date}, status='{self.status}')>"
