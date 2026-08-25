from datetime import timedelta
import pytest
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.utils.constants import UserRole
from app.utils.errors import UnauthorizedException

# --- Security Functions Tests ---

def test_password_hashing_uniqueness():
    """Verify password hashing produces different hashes for identical passwords due to salt."""
    raw_password = "SecurePassword123!"
    hash1 = hash_password(raw_password)
    hash2 = hash_password(raw_password)

    assert hash1 != hash2
    assert hash1.startswith("$2b$") or hash1.startswith("$2a$")
    assert hash2.startswith("$2b$") or hash2.startswith("$2a$")


def test_password_verification():
    """Verify password verification logic for correct and incorrect plaintext inputs."""
    raw_password = "SecurePassword123!"
    hashed = hash_password(raw_password)

    assert verify_password(raw_password, hashed) is True
    assert verify_password("WrongPassword123!", hashed) is False


def test_jwt_token_creation_and_decoding():
    """Verify JWT token creation embeds claims correctly and decodes successfully."""
    user_id = 42
    claims = {
        "email": "testuser@example.com",
        "role": UserRole.MANAGER.value,
        "is_active": True,
    }

    token = create_access_token(subject=user_id, extra_claims=claims)
    assert isinstance(token, str)
    assert len(token) > 20

    decoded = decode_access_token(token)
    assert decoded["sub"] == "42"
    assert decoded["email"] == "testuser@example.com"
    assert decoded["role"] == "MANAGER"
    assert decoded["is_active"] is True
    assert "exp" in decoded
    assert "iat" in decoded


def test_jwt_expired_token_raises_unauthorized():
    """Verify decoding an expired JWT token raises UnauthorizedException."""
    token = create_access_token(
        subject=101,
        expires_delta=timedelta(seconds=-10),  # Expired in past
    )

    with pytest.raises(UnauthorizedException) as exc_info:
        decode_access_token(token)

    assert exc_info.value.status_code == 401
    assert exc_info.value.error_code == "INVALID_TOKEN"


def test_jwt_invalid_signature_raises_unauthorized():
    """Verify decoding a tampered JWT token raises UnauthorizedException."""
    valid_token = create_access_token(subject=101)
    tampered_token = valid_token[:-4] + "abcd"

    with pytest.raises(UnauthorizedException) as exc_info:
        decode_access_token(tampered_token)

    assert exc_info.value.status_code == 401


# --- API Endpoint Registration Tests (Phase 3) ---

def test_register_valid_intern(client):
    """Valid intern registration creates account with role INTERN and is_active=True."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "intern@test.com",
            "password": "SecurePass123!",
            "full_name": "Test Intern",
            "role": "INTERN",
        },
    )
    assert response.status_code == 201
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["email"] == "intern@test.com"
    assert json_data["data"]["full_name"] == "Test Intern"
    assert json_data["data"]["role"] == "INTERN"
    assert json_data["data"]["is_active"] is True
    assert "password_hash" not in json_data["data"]


def test_register_valid_manager(client):
    """Valid manager registration creates account with role MANAGER and is_active=False."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "manager@test.com",
            "password": "SecurePass123!",
            "full_name": "Test Manager",
            "role": "MANAGER",
        },
    )
    assert response.status_code == 201
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["role"] == "MANAGER"
    assert json_data["data"]["is_active"] is False


def test_register_invalid_admin(client):
    """Self-registration as ADMIN is forbidden and returns HTTP 400 Bad Request."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "admin@test.com",
            "password": "SecurePass123!",
            "full_name": "Admin User",
            "role": "ADMIN",
        },
    )
    assert response.status_code == 400
    json_data = response.json()
    assert json_data["success"] is False
    assert json_data["error_code"] == "INVALID_ROLE"


def test_register_duplicate_email(client):
    """Attempting to register with an existing email returns HTTP 400 Bad Request."""
    payload = {
        "email": "unique@test.com",
        "password": "SecurePass123!",
        "full_name": "First User",
        "role": "INTERN",
    }
    first_res = client.post("/api/v1/auth/register", json=payload)
    assert first_res.status_code == 201

    duplicate_res = client.post("/api/v1/auth/register", json=payload)
    assert duplicate_res.status_code == 400
    json_data = duplicate_res.json()
    assert json_data["success"] is False
    assert json_data["error_code"] == "EMAIL_EXISTS"


def test_register_weak_password(client):
    """Registration with a weak password fails with HTTP 400 Bad Request."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "weak@test.com",
            "password": "weak",
            "full_name": "Weak User",
            "role": "INTERN",
        },
    )
    assert response.status_code == 400
    json_data = response.json()
    assert json_data["success"] is False
    assert json_data["error_code"] == "WEAK_PASSWORD"


def test_register_invalid_email(client):
    """Registration with an invalid email format fails with HTTP 422 Unprocessable Entity."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "invalid-email-format",
            "password": "SecurePass123!",
            "full_name": "Invalid Email User",
            "role": "INTERN",
        },
    )
    assert response.status_code == 422


# --- API Endpoint Login Tests (Phase 4) ---

def test_login_valid_credentials(client):
    """Valid credentials returns HTTP 200 OK with access token and user payload."""
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "loginuser@test.com",
            "password": "SecurePass123!",
            "full_name": "Login User",
            "role": "INTERN",
        },
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "loginuser@test.com",
            "password": "SecurePass123!",
        },
    )
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is True
    assert "access_token" in json_data["data"]
    assert json_data["data"]["token_type"] == "bearer"
    assert json_data["data"]["user"]["email"] == "loginuser@test.com"


def test_login_invalid_password(client):
    """Wrong password returns HTTP 401 Unauthorized with INVALID_CREDENTIALS."""
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "wrongpwd@test.com",
            "password": "SecurePass123!",
            "full_name": "User One",
            "role": "INTERN",
        },
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "wrongpwd@test.com",
            "password": "WrongPassword123!",
        },
    )
    assert response.status_code == 401
    json_data = response.json()
    assert json_data["success"] is False
    assert json_data["error_code"] == "INVALID_CREDENTIALS"


def test_login_nonexistent_user(client):
    """Nonexistent email returns HTTP 401 Unauthorized with generic error message."""
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "nonexistent@test.com",
            "password": "AnyPassword123!",
        },
    )
    assert response.status_code == 401
    json_data = response.json()
    assert json_data["success"] is False
    assert json_data["error_code"] == "INVALID_CREDENTIALS"


def test_login_inactive_user(client):
    """Inactive user (e.g. newly registered MANAGER) cannot login and gets HTTP 401."""
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "inactive_mgr@test.com",
            "password": "SecurePass123!",
            "full_name": "Inactive Manager",
            "role": "MANAGER",
        },
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "inactive_mgr@test.com",
            "password": "SecurePass123!",
        },
    )
    assert response.status_code == 401
    json_data = response.json()
    assert json_data["success"] is False
    assert json_data["error_code"] == "ACCOUNT_INACTIVE"


def test_login_token_structure(client):
    """Returned JWT access token contains valid subject and user claims."""
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "tokenuser@test.com",
            "password": "SecurePass123!",
            "full_name": "Token User",
            "role": "INTERN",
        },
    )

    login_res = client.post(
        "/api/v1/auth/login",
        json={
            "email": "tokenuser@test.com",
            "password": "SecurePass123!",
        },
    )
    token = login_res.json()["data"]["access_token"]
    decoded = decode_access_token(token)

    assert decoded["email"] == "tokenuser@test.com"
    assert decoded["role"] == "INTERN"
    assert decoded["is_active"] is True
