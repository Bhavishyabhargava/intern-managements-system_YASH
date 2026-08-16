import logging
import math
from typing import Optional
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.user import Manager, User
from app.repositories.user import InternRepository, ManagerRepository, UserRepository
from app.schemas.common import PaginatedData
from app.schemas.user import (
    InternResponse,
    ManagerCreate,
    ManagerDetailResponse,
    ManagerListItemResponse,
    ManagerResponse,
    UserCreate,
    UserResponse,
    UserUpdate,
)
from app.services.auth_service import AuthService
from app.utils.constants import UserRole
from app.utils.errors import BadRequestException, NotFoundException

logger = logging.getLogger("ims_admin_service")


class AdminService:
    """Business Logic Service for System Administrator operations."""

    @classmethod
    def create_manager(cls, db: Session, manager_in: ManagerCreate) -> ManagerResponse:
        """
        Admin workflow to create a new Department Manager profile.
        """
        init_password = manager_in.password or "Manager@123"
        AuthService.validate_password_strength(init_password)

        existing_user = UserRepository.get_by_email(db, email=manager_in.email)
        if existing_user:
            raise BadRequestException("Email already exists", error_code="EMAIL_EXISTS")

        pwd_hash = hash_password(init_password)

        user_create = UserCreate(
            email=manager_in.email,
            password=init_password,
            full_name=manager_in.full_name,
            role=UserRole.MANAGER,
        )
        user = UserRepository.create(
            db=db,
            user_in=user_create,
            password_hash=pwd_hash,
            is_active=True,
        )

        manager = ManagerRepository.create(
            db=db,
            user_id=user.id,
            department=manager_in.department,
            phone=manager_in.phone,
        )

        return ManagerResponse.model_validate(manager)

    @classmethod
    def list_managers(
        cls,
        db: Session,
        page: int = 1,
        page_size: int = 10,
        is_active: Optional[bool] = None,
        search: Optional[str] = None,
    ) -> PaginatedData[ManagerListItemResponse]:
        """List all managers with pagination, active status filtering, keyword search, and intern counts."""
        skip = (page - 1) * page_size
        managers, total = ManagerRepository.list_managers(
            db=db,
            skip=skip,
            limit=page_size,
            is_active=is_active,
            search=search,
        )

        items = []
        for mgr in managers:
            try:
                count = ManagerRepository.get_intern_count_for_manager(db, manager_id=mgr.id)
                items.append(
                    ManagerListItemResponse(
                        id=mgr.id,
                        user=UserResponse.model_validate(mgr.user),
                        department=mgr.department,
                        phone=mgr.phone,
                        intern_count=count,
                        created_at=mgr.created_at,
                        updated_at=mgr.updated_at,
                    )
                )
            except Exception as e:
                logger.error(f"Error building manager list item {mgr.id}: {e}")

        total_pages = math.ceil(total / page_size) if total > 0 else 0

        return PaginatedData(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        )

    @classmethod
    def get_manager_detail(cls, db: Session, manager_id: int) -> ManagerDetailResponse:
        """Fetch detailed manager profile including assigned interns and summary metrics."""
        mgr = ManagerRepository.get_by_id(db, manager_id=manager_id)
        if not mgr:
            raise NotFoundException("Manager not found", error_code="MANAGER_NOT_FOUND")

        interns, count = InternRepository.list_by_manager(db, manager_id=manager_id, skip=0, limit=100)
        intern_responses = []
        for i in interns:
            try:
                intern_responses.append(InternResponse.model_validate(i))
            except Exception as e:
                logger.error(f"Error validating intern record {i.id}: {e}")

        return ManagerDetailResponse(
            id=mgr.id,
            user=UserResponse.model_validate(mgr.user),
            department=mgr.department,
            phone=mgr.phone,
            created_at=mgr.created_at,
            updated_at=mgr.updated_at,
            interns=intern_responses,
            interns_count=count,
        )

    @classmethod
    def activate_manager(cls, db: Session, manager_id: int) -> Manager:
        """Activate a manager account."""
        mgr = ManagerRepository.get_by_id(db, manager_id=manager_id)
        if not mgr:
            raise NotFoundException("Manager not found", error_code="MANAGER_NOT_FOUND")

        UserRepository.update(db=db, db_user=mgr.user, user_in=UserUpdate(is_active=True))
        return mgr

    @classmethod
    def deactivate_manager(cls, db: Session, manager_id: int) -> Manager:
        """Deactivate a manager account."""
        mgr = ManagerRepository.get_by_id(db, manager_id=manager_id)
        if not mgr:
            raise NotFoundException("Manager not found", error_code="MANAGER_NOT_FOUND")

        UserRepository.update(db=db, db_user=mgr.user, user_in=UserUpdate(is_active=False))
        return mgr
