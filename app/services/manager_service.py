import logging
import math
from datetime import datetime
from typing import Tuple
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.user import Intern, Manager, User
from app.repositories.user import InternRepository, ManagerRepository, UserRepository
from app.schemas.common import PaginatedData
from app.schemas.user import InternCreate, InternResponse, InternUpdate, UserCreate
from app.services.auth_service import AuthService
from app.services.email_service import EmailService
from app.utils.constants import UserRole
from app.utils.errors import BadRequestException, NotFoundException

logger = logging.getLogger("ims_manager_service")


class ManagerService:
    """Business Logic Service for Department Manager workflows."""

    @classmethod
    def get_profile(cls, db: Session, manager_user: User) -> Manager:
        """Fetch profile details for the currently logged-in manager."""
        manager_profile = ManagerRepository.get_by_user_id(db, user_id=manager_user.id)
        if not manager_profile:
            raise NotFoundException("Manager profile not found", error_code="MANAGER_NOT_FOUND")
        return manager_profile

    @classmethod
    def register_intern(cls, db: Session, manager_user: User, intern_in: InternCreate) -> Intern:
        """
        Manager workflow to register a new Intern under their supervision.
        """
        manager_profile = cls.get_profile(db, manager_user)
        AuthService.validate_password_strength(intern_in.password)

        existing_user = UserRepository.get_by_email(db, email=intern_in.email)
        if existing_user:
            raise BadRequestException("Email already exists", error_code="EMAIL_EXISTS")

        pwd_hash = hash_password(intern_in.password)

        user_create = UserCreate(
            email=intern_in.email,
            password=intern_in.password,
            full_name=intern_in.full_name,
            role=UserRole.INTERN,
        )
        user = UserRepository.create(
            db=db,
            user_in=user_create,
            password_hash=pwd_hash,
            is_active=True,
        )

        intern = InternRepository.create(
            db=db,
            user_id=user.id,
            manager_id=manager_profile.id,
            college=intern_in.college,
            major=intern_in.major,
        )

        try:
            EmailService.send_welcome_intern_email(
                to_email=intern_in.email,
                full_name=intern_in.full_name,
                raw_password=intern_in.password,
                manager_name=manager_user.full_name,
                technology=intern_in.major if intern_in.major else "Software Engineering",
                start_date=datetime.now().strftime("%B %d, %Y"),
            )
        except Exception as e:
            logger.error(f"Failed to send email notification to {intern_in.email}: {e}")

        return intern

    @classmethod
    def list_assigned_interns(
        cls,
        db: Session,
        manager_user: User,
        page: int = 1,
        page_size: int = 10,
    ) -> PaginatedData[InternResponse]:
        """List all interns assigned to the calling manager with pagination."""
        manager_profile = cls.get_profile(db, manager_user)

        skip = (page - 1) * page_size
        interns, total = InternRepository.list_by_manager(
            db=db,
            manager_id=manager_profile.id,
            skip=skip,
            limit=page_size,
        )

        items = [InternResponse.model_validate(i) for i in interns]
        total_pages = math.ceil(total / page_size) if total > 0 else 0

        return PaginatedData(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    @classmethod
    def get_intern_detail(cls, db: Session, manager_user: User, intern_id: int) -> Intern:
        """
        Fetch details for a specific intern.
        Allows viewing/deleting if assigned to this manager OR if unassigned.
        """
        manager_profile = cls.get_profile(db, manager_user)

        intern = InternRepository.get_by_id(db, intern_id=intern_id)
        if not intern:
            raise NotFoundException("Intern not found", error_code="INTERN_NOT_FOUND")

        if intern.manager_id is not None and intern.manager_id != manager_profile.id:
            raise NotFoundException("Intern is assigned to another manager", error_code="INTERN_NOT_ASSIGNED")

        return intern

    @classmethod
    def update_intern(
        cls,
        db: Session,
        manager_user: User,
        intern_id: int,
        intern_in: InternUpdate,
    ) -> Intern:
        """Update intern profile information."""
        intern = cls.get_intern_detail(db, manager_user=manager_user, intern_id=intern_id)
        updated_intern = InternRepository.update(db=db, db_intern=intern, intern_in=intern_in)
        return updated_intern

    @classmethod
    def delete_intern(cls, db: Session, manager_user: User, intern_id: int) -> None:
        """Delete/remove an intern profile."""
        intern = cls.get_intern_detail(db, manager_user=manager_user, intern_id=intern_id)
        InternRepository.delete(db=db, db_intern=intern)
