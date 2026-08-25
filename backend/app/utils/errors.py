from typing import Any, Optional
from fastapi import HTTPException, status


class AppException(HTTPException):
    """Base application exception."""

    def __init__(
        self,
        status_code: int,
        message: str,
        error_code: Optional[str] = None,
        data: Any = None,
    ):
        super().__init__(status_code=status_code, detail=message)
        self.message = message
        self.error_code = error_code or "APPLICATION_ERROR"
        self.data = data


class BadRequestException(AppException):
    """400 Bad Request Exception."""

    def __init__(self, message: str, error_code: str = "BAD_REQUEST"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            message=message,
            error_code=error_code,
        )


class UnauthorizedException(AppException):
    """401 Unauthorized Exception."""

    def __init__(self, message: str = "Could not validate credentials", error_code: str = "UNAUTHORIZED"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            message=message,
            error_code=error_code,
        )


class ForbiddenException(AppException):
    """403 Forbidden Exception."""

    def __init__(self, message: str = "Permission denied", error_code: str = "FORBIDDEN"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            message=message,
            error_code=error_code,
        )


class NotFoundException(AppException):
    """404 Not Found Exception."""

    def __init__(self, message: str = "Resource not found", error_code: str = "NOT_FOUND"):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            message=message,
            error_code=error_code,
        )


class ConflictException(AppException):
    """409 Conflict Exception."""

    def __init__(self, message: str = "Resource conflict", error_code: str = "CONFLICT"):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            message=message,
            error_code=error_code,
        )
