from typing import Generator
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import decode_access_token
from app.database.session import SessionLocal
from app.models.user import User
from app.repositories.user import UserRepository
from app.utils.constants import UserRole
from app.utils.errors import ForbiddenException, UnauthorizedException

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_STR}/auth/login"
)


def get_db() -> Generator[Session, None, None]:
    """FastAPI Dependency for database session injection with auto-close cleanup."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    Extract JWT token from Authorization header, validate token signature & expiration,
    and return current active User record from database.
    
    Raises:
    - UnauthorizedException (HTTP 401) if missing, invalid signature, expired, or user inactive.
    """
    payload = decode_access_token(token)
    user_id_str: str = payload.get("sub")
    if not user_id_str:
        raise UnauthorizedException(
            message="Could not validate credentials",
            error_code="INVALID_TOKEN",
        )

    try:
        user_id = int(user_id_str)
    except ValueError as e:
        raise UnauthorizedException(
            message="Invalid user identifier in token",
            error_code="INVALID_TOKEN",
        ) from e

    user = UserRepository.get_by_id(db, user_id=user_id)
    if not user:
        raise UnauthorizedException(
            message="User not found",
            error_code="USER_NOT_FOUND",
        )

    if not user.is_active:
        raise UnauthorizedException(
            message="User account is inactive",
            error_code="ACCOUNT_INACTIVE",
        )

    return user


def get_current_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    FastAPI Dependency requiring ADMIN role.
    Raises ForbiddenException (HTTP 403) if user is not an Admin.
    """
    role_val = current_user.role.value if hasattr(current_user.role, "value") else str(current_user.role)
    if role_val != UserRole.ADMIN.value:
        raise ForbiddenException(
            message="Admin access required",
            error_code="ADMIN_REQUIRED",
        )
    return current_user


def get_current_manager(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    FastAPI Dependency requiring MANAGER role.
    Raises ForbiddenException (HTTP 403) if user is not a Manager.
    """
    role_val = current_user.role.value if hasattr(current_user.role, "value") else str(current_user.role)
    if role_val != UserRole.MANAGER.value:
        raise ForbiddenException(
            message="Manager access required",
            error_code="MANAGER_REQUIRED",
        )
    return current_user


def get_current_intern(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    FastAPI Dependency requiring INTERN role.
    Raises ForbiddenException (HTTP 403) if user is not an Intern.
    """
    role_val = current_user.role.value if hasattr(current_user.role, "value") else str(current_user.role)
    if role_val != UserRole.INTERN.value:
        raise ForbiddenException(
            message="Intern access required",
            error_code="INTERN_REQUIRED",
        )
    return current_user
