from datetime import datetime
from sqlalchemy import JSON, Column, DateTime, ForeignKey, Index, Integer, String
from sqlalchemy.orm import backref, relationship
from app.database.base import Base


class ActivityLog(Base):
    """
    ActivityLog SQLAlchemy ORM model for recording platform audit trails.
    
    Relationships:
    - N:1 with User model (user_id, ON DELETE SET NULL)
    """

    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    action = Column(String(100), nullable=False, index=True)
    entity_type = Column(String(50), nullable=True)
    entity_id = Column(Integer, nullable=True)
    details = Column(JSON, nullable=True)
    ip_address = Column(String(45), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    user = relationship("User", backref=backref("activity_logs"))

    __table_args__ = (
        Index("idx_activity_user_id", "user_id"),
        Index("idx_activity_action", "action"),
        Index("idx_activity_created_at", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<ActivityLog(id={self.id}, action='{self.action}', user_id={self.user_id}, created_at={self.created_at})>"
