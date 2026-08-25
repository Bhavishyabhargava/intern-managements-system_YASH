from datetime import timedelta
from app.core.security import create_access_token


def test_get_current_user_valid_token(client):
    """Valid JWT Bearer token in Authorization header returns 200 OK and current user profile."""
    reg_res = client.post(
        "/api/v1/auth/register",
        json={
            "email": "current_user@test.com",
            "password": "SecurePass123!",
            "full_name": "Current User Test",
            "role": "INTERN",
        },
    )
    assert reg_res.status_code == 201

    login_res = client.post(
        "/api/v1/auth/login",
        json={
            "email": "current_user@test.com",
            "password": "SecurePass123!",
        },
    )
    token = login_res.json()["data"]["access_token"]

    headers = {"Authorization": f"Bearer {token}"}
    me_res = client.get("/api/v1/auth/me", headers=headers)
    assert me_res.status_code == 200
    json_data = me_res.json()
    assert json_data["success"] is True
    assert json_data["data"]["email"] == "current_user@test.com"
    assert json_data["data"]["full_name"] == "Current User Test"
    assert json_data["data"]["role"] == "INTERN"


def test_get_current_user_missing_token(client):
    """Missing Authorization header returns HTTP 401 Unauthorized."""
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_get_current_user_invalid_token(client):
    """Invalid Bearer token string returns HTTP 401 Unauthorized."""
    headers = {"Authorization": "Bearer invalid.token.string.here"}
    response = client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 401


def test_get_current_user_expired_token(client):
    """Expired Bearer token returns HTTP 401 Unauthorized."""
    expired_token = create_access_token(
        subject=1,
        expires_delta=timedelta(seconds=-60),
    )
    headers = {"Authorization": f"Bearer {expired_token}"}
    response = client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 401
