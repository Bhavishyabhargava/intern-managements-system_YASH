from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator
from app.schemas.user import UserResponse
from app.utils.constants import UserRole


class LoginRequest(BaseModel):
    """Payload schema for user login endpoint."""

    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    """Payload schema for user registration endpoint."""

    email: EmailStr
    password: str
    full_name: str
    role: UserRole = UserRole.INTERN

    @field_validator("full_name")
    @classmethod
    def validate_full_name_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Full name cannot be empty")
        return v.strip()


class TokenResponse(BaseModel):
    """Schema for authentication token response."""

    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class TokenPayload(BaseModel):
    """Schema representing claims decoded from JWT access token."""

    sub: Optional[str] = None
    email: Optional[str] = None
    full_name: Optional[str] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None
    exp: Optional[int] = None
    iat: Optional[int] = None
