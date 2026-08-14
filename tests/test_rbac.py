from fastapi import APIRouter, Depends, status
from app.api.v1.endpoints.auth import router as auth_router
from app.core.dependencies import (
    get_current_admin,
    get_current_intern,
    get_current_manager,
)
from app.models.user import User
from app.schemas.common import ResponseModel
from app.schemas.user import UserResponse
from app.utils.constants import UserRole

# Temporary test endpoints to verify RBAC protection
test_rbac_router = APIRouter(prefix="/test-rbac")


@test_rbac_router.get("/admin-only", response_model=ResponseModel[UserResponse])
def admin_only_route(current_user: User = Depends(get_current_admin)):
    return ResponseModel(success=True, message="Admin route accessed", data=UserResponse.model_validate(current_user))


@test_rbac_router.get("/manager-only", response_model=ResponseModel[UserResponse])
def manager_only_route(current_user: User = Depends(get_current_manager)):
    return ResponseModel(success=True, message="Manager route accessed", data=UserResponse.model_validate(current_user))


@test_rbac_router.get("/intern-only", response_model=ResponseModel[UserResponse])
def intern_only_route(current_user: User = Depends(get_current_intern)):
    return ResponseModel(success=True, message="Intern route accessed", data=UserResponse.model_validate(current_user))


def test_rbac_dependencies_enforcement(client, db_session):
    """Test RBAC dependencies grant access to matching roles and block mismatched roles with 403 Forbidden."""
    from app.main import app
    from app.models.user import User
    from app.core.security import create_access_token, hash_password

    # Include test RBAC router
    app.include_router(test_rbac_router)

    # 1. Create Admin, Manager, and Intern users directly in test DB
    admin_user = User(
        email="admin_rbac@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Admin RBAC",
        role=UserRole.ADMIN.value,
        is_active=True,
    )
    manager_user = User(
        email="manager_rbac@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Manager RBAC",
        role=UserRole.MANAGER.value,
        is_active=True,
    )
    intern_user = User(
        email="intern_rbac@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Intern RBAC",
        role=UserRole.INTERN.value,
        is_active=True,
    )
    db_session.add_all([admin_user, manager_user, intern_user])
    db_session.commit()
    db_session.refresh(admin_user)
    db_session.refresh(manager_user)
    db_session.refresh(intern_user)

    # Generate Bearer tokens
    admin_token = create_access_token(subject=admin_user.id, extra_claims={"role": "ADMIN"})
    manager_token = create_access_token(subject=manager_user.id, extra_claims={"role": "MANAGER"})
    intern_token = create_access_token(subject=intern_user.id, extra_claims={"role": "INTERN"})

    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    manager_headers = {"Authorization": f"Bearer {manager_token}"}
    intern_headers = {"Authorization": f"Bearer {intern_token}"}

    # --- Test /admin-only route ---
    assert client.get("/test-rbac/admin-only", headers=admin_headers).status_code == 200
    assert client.get("/test-rbac/admin-only", headers=manager_headers).status_code == 403
    assert client.get("/test-rbac/admin-only", headers=intern_headers).status_code == 403

    # --- Test /manager-only route ---
    assert client.get("/test-rbac/manager-only", headers=manager_headers).status_code == 200
    assert client.get("/test-rbac/manager-only", headers=admin_headers).status_code == 403
    assert client.get("/test-rbac/manager-only", headers=intern_headers).status_code == 403

    # --- Test /intern-only route ---
    assert client.get("/test-rbac/intern-only", headers=intern_headers).status_code == 200
    assert client.get("/test-rbac/intern-only", headers=admin_headers).status_code == 403
    assert client.get("/test-rbac/intern-only", headers=manager_headers).status_code == 403
