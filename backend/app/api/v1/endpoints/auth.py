from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.schemas.common import ResponseModel
from app.schemas.user import UserResponse
from app.services.auth_service import AuthService

router = APIRouter()


@router.post(
    "/register",
    response_model=ResponseModel[UserResponse],
    status_code=status.HTTP_201_CREATED,
    summary="User Registration API",
    description="""
    Register a new user account with email, password, full name, and role.
    
    Validation & Rules:
    - Email must be unique (case-insensitive) and valid format.
    - Password must be >= 8 characters with upper, lower, digit, and special character.
    - Role must be INTERN (creates active account) or MANAGER (creates inactive account requiring admin activation).
    - Cannot self-register as ADMIN (returns 400 Bad Request).
    """,
)
def register(
    register_data: RegisterRequest,
    db: Session = Depends(get_db),
):
    """Public registration route handler."""
    created_user = AuthService.register_user(db=db, register_data=register_data)
    user_response = UserResponse.model_validate(created_user)

    return ResponseModel(
        success=True,
        message="User registered successfully",
        data=user_response,
    )


@router.post(
    "/login",
    response_model=ResponseModel[TokenResponse],
    status_code=status.HTTP_200_OK,
    summary="User Login API",
    description="""
    Authenticate user credentials (email & password) and issue signed JWT access token.
    
    Validation & Rules:
    - User account must exist and password must match.
    - User account must be active (is_active == True). Inactive accounts return HTTP 401.
    """,
)
def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db),
):
    """Public login route handler."""
    token_response = AuthService.authenticate_user(db=db, login_data=login_data)

    return ResponseModel(
        success=True,
        message="Login successful",
        data=token_response,
    )


@router.get(
    "/me",
    response_model=ResponseModel[UserResponse],
    status_code=status.HTTP_200_OK,
    summary="Current User Profile API",
    description="Fetch details of the currently authenticated user extracted from JWT Authorization token.",
)
def get_me(
    current_user: User = Depends(get_current_user),
):
    """Protected profile route handler."""
    user_response = UserResponse.model_validate(current_user)

    return ResponseModel(
        success=True,
        message="User profile retrieved successfully",
        data=user_response,
    )
