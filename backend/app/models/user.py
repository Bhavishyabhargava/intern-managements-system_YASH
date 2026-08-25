from datetime import datetime
from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import backref, relationship
from app.database.base import Base
from app.utils.constants import UserRole


class User(Base):
    """
    Core User SQLAlchemy ORM model for system authentication and identity management.
    
    Relationships:
    - 1:1 with Admin profile (admin_profile)
    - 1:1 with Manager profile (manager_profile)
    - 1:1 with Intern profile (intern_profile)
    """

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, index=True, default=UserRole.INTERN.value)
    is_active = Column(Boolean, default=False, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    __table_args__ = (
        Index("idx_email", "email"),
        Index("idx_role", "role"),
        Index("idx_is_active", "is_active"),
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email='{self.email}', role='{self.role}', is_active={self.is_active})>"


class Admin(Base):
    """
    Extended profile for System Administrators.
    Relationships:
    - 1:1 with User model
    """

    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    user = relationship("User", backref=backref("admin_profile", uselist=False, cascade="all, delete-orphan"))

    __table_args__ = (
        Index("idx_admin_user_id", "user_id"),
    )

    def __repr__(self) -> str:
        return f"<Admin(id={self.id}, user_id={self.user_id})>"


class Manager(Base):
    """
    Extended profile for Department Managers.
    Relationships:
    - 1:1 with User model
    - 1:N with Intern model
    - 1:N with Project model (Phase 13)
    """

    __tablename__ = "managers"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    department = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    user = relationship("User", backref=backref("manager_profile", uselist=False, cascade="all, delete-orphan"))

    __table_args__ = (
        Index("idx_manager_user_id", "user_id"),
    )

    def __repr__(self) -> str:
        return f"<Manager(id={self.id}, user_id={self.user_id}, department='{self.department}')>"


class Intern(Base):
    """
    Extended profile for Interns under Manager supervision.
    
    Relationships:
    - 1:1 with User model
    - N:1 with Manager model (manager_id, ON DELETE RESTRICT prevents orphaned interns)
    """

    __tablename__ = "interns"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    manager_id = Column(
        Integer,
        ForeignKey("managers.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )
    college = Column(String(255), nullable=True)
    major = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    avatar_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    user = relationship("User", backref=backref("intern_profile", uselist=False, cascade="all, delete-orphan"))
    manager = relationship("Manager", backref=backref("assigned_interns", cascade="all"))

    __table_args__ = (
        Index("idx_intern_user_id", "user_id"),
        Index("idx_intern_manager_id", "manager_id"),
        UniqueConstraint("user_id", "manager_id", name="uq_intern_user_manager"),
    )

    def __repr__(self) -> str:
        return f"<Intern(id={self.id}, user_id={self.user_id}, manager_id={self.manager_id}, college='{self.college}')>"
