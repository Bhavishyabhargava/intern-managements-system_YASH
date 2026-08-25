import re
from sqlalchemy.orm import Session
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import Intern, Manager, User
from app.repositories.user import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.schemas.user import UserCreate, UserResponse
from app.utils.constants import UserRole
from app.utils.errors import BadRequestException, UnauthorizedException


class AuthService:
    """Business Logic Service for Authentication, User Registration, and Login workflows."""

    @staticmethod
    def validate_password_strength(password: str) -> None:
        """
        Validate password meets security complexity requirements.
        Business Rules:
        - Minimum 8 characters
        - Must contain at least one uppercase letter
        - Must contain at least one lowercase letter
        - Must contain at least one digit
        - Must contain at least one special character (@, #, $, %, &, *, !, etc.)
        """
        if len(password) < 8:
            raise BadRequestException("Password must be at least 8 characters long", error_code="WEAK_PASSWORD")
        if not re.search(r"[A-Z]", password):
            raise BadRequestException("Password must contain at least one uppercase letter", error_code="WEAK_PASSWORD")
        if not re.search(r"[a-z]", password):
            raise BadRequestException("Password must contain at least one lowercase letter", error_code="WEAK_PASSWORD")
        if not re.search(r"\d", password):
            raise BadRequestException("Password must contain at least one number", error_code="WEAK_PASSWORD")
        if not re.search(r"[@#$%&*!]", password):
            raise BadRequestException("Password must contain at least one special character (@#$%&*!)", error_code="WEAK_PASSWORD")

    @classmethod
    def register_user(cls, db: Session, register_data: RegisterRequest) -> User:
        """
        Register a new user account with validation and role processing.
        
        Business Rules:
        - Email must be unique across system (case-insensitive).
        - Password must meet complexity rules.
        - Self-registration as ADMIN is forbidden (raises 400).
        - Role MANAGER creates account with is_active=False (requires admin approval).
        - Role INTERN creates account with is_active=True and auto-creates Intern profile.
        """
        # Rule 1: Cannot self-register as ADMIN
        role_val = register_data.role.value if hasattr(register_data.role, "value") else str(register_data.role)
        if role_val == UserRole.ADMIN.value:
            raise BadRequestException("Self-registration as ADMIN is not allowed", error_code="INVALID_ROLE")

        # Rule 2: Validate password strength
        cls.validate_password_strength(register_data.password)

        # Rule 3: Enforce email uniqueness
        existing_user = UserRepository.get_by_email(db, email=register_data.email)
        if existing_user:
            raise BadRequestException("Email already exists", error_code="EMAIL_EXISTS")

        # Rule 4: Determine initial account active status based on role
        is_active = True if role_val == UserRole.INTERN.value else False

        # Rule 5: Hash password with bcrypt
        pwd_hash = hash_password(register_data.password)

        # Create user schema instance for repository
        user_create = UserCreate(
            email=register_data.email,
            password=register_data.password,
            full_name=register_data.full_name,
            role=register_data.role,
        )

        # Save to database via UserRepository
        created_user = UserRepository.create(
            db=db,
            user_in=user_create,
            password_hash=pwd_hash,
            is_active=is_active,
        )

        # Auto-create profile record for INTERN or MANAGER
        if role_val == UserRole.INTERN.value:
            intern_profile = Intern(user_id=created_user.id, college="General", major="General")
            db.add(intern_profile)
            db.commit()
            db.refresh(intern_profile)
        elif role_val == UserRole.MANAGER.value:
            manager_profile = Manager(user_id=created_user.id, department="General")
            db.add(manager_profile)
            db.commit()
            db.refresh(manager_profile)

        return created_user

    @classmethod
    def authenticate_user(cls, db: Session, login_data: LoginRequest) -> TokenResponse:
        """
        Authenticate user credentials and generate signed JWT access token.
        
        Security Controls:
        - Generic error message on nonexistent email or wrong password (prevents user enumeration).
        - Enforces active account requirement (is_active == True).
        """
        user = UserRepository.get_by_email(db, email=login_data.email)
        if not user or not verify_password(login_data.password, user.password_hash):
            raise UnauthorizedException(
                message="Invalid email or password",
                error_code="INVALID_CREDENTIALS",
            )

        if not user.is_active:
            raise UnauthorizedException(
                message="Account is inactive. Pending administrator approval.",
                error_code="ACCOUNT_INACTIVE",
            )

        # Create JWT payload claims
        token_claims = {
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "is_active": user.is_active,
        }

        # Issue signed access token
        access_token = create_access_token(
            subject=user.id,
            extra_claims=token_claims,
        )

        user_response = UserResponse.model_validate(user)
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user=user_response,
        )
