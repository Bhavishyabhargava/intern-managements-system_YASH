from app.core.security import create_access_token, hash_password
from app.models.user import Manager, User
from app.utils.constants import UserRole


def test_create_manager_success(client, db_session):
    """Admin can create manager, returning 201 Created with role MANAGER and is_active=False."""
    admin_user = User(
        email="admin_creator@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Admin Creator",
        role=UserRole.ADMIN.value,
        is_active=True,
    )
    db_session.add(admin_user)
    db_session.commit()
    db_session.refresh(admin_user)

    token = create_access_token(subject=admin_user.id, extra_claims={"role": "ADMIN"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/v1/admin/managers",
        headers=headers,
        json={
            "email": "new_manager@test.com",
            "full_name": "New Manager",
            "department": "Engineering",
            "phone": "+91-9876543210",
        },
    )
    assert response.status_code == 201
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["department"] == "Engineering"
    assert json_data["data"]["phone"] == "+91-9876543210"
    assert json_data["data"]["user"]["role"] == "MANAGER"
    assert json_data["data"]["user"]["is_active"] is False


def test_create_manager_not_admin(client, db_session):
    """Non-admin (e.g. Intern) cannot create manager and gets HTTP 403 Forbidden."""
    intern_user = User(
        email="intern_attempt@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Intern User",
        role=UserRole.INTERN.value,
        is_active=True,
    )
    db_session.add(intern_user)
    db_session.commit()
    db_session.refresh(intern_user)

    token = create_access_token(subject=intern_user.id, extra_claims={"role": "INTERN"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/v1/admin/managers",
        headers=headers,
        json={
            "email": "forbidden_manager@test.com",
            "full_name": "Forbidden Manager",
            "department": "Engineering",
        },
    )
    assert response.status_code == 403


def test_create_manager_duplicate_email(client, db_session):
    """Attempting to create manager with duplicate email returns HTTP 400 Bad Request."""
    admin_user = User(
        email="admin_dup@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Admin Dup",
        role=UserRole.ADMIN.value,
        is_active=True,
    )
    db_session.add(admin_user)
    db_session.commit()

    token = create_access_token(subject=admin_user.id, extra_claims={"role": "ADMIN"})
    headers = {"Authorization": f"Bearer {token}"}

    payload = {
        "email": "dup_mgr@test.com",
        "full_name": "Duplicate Manager",
        "department": "Product",
    }
    first_res = client.post("/api/v1/admin/managers", headers=headers, json=payload)
    assert first_res.status_code == 201

    second_res = client.post("/api/v1/admin/managers", headers=headers, json=payload)
    assert second_res.status_code == 400
    json_data = second_res.json()
    assert json_data["error_code"] == "EMAIL_EXISTS"


def test_get_all_managers_pagination(client, db_session):
    """Admin can list managers with pagination metadata."""
    admin_user = User(
        email="admin_lister@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Admin Lister",
        role=UserRole.ADMIN.value,
        is_active=True,
    )
    db_session.add(admin_user)
    db_session.commit()

    token = create_access_token(subject=admin_user.id, extra_claims={"role": "ADMIN"})
    headers = {"Authorization": f"Bearer {token}"}

    for i in range(1, 4):
        u = User(
            email=f"list_mgr_{i}@test.com",
            password_hash=hash_password("SecurePass123!"),
            full_name=f"Manager {i}",
            role=UserRole.MANAGER.value,
            is_active=True,
        )
        db_session.add(u)
        db_session.commit()
        m = Manager(user_id=u.id, department=f"Dept {i}")
        db_session.add(m)
        db_session.commit()

    response = client.get("/api/v1/admin/managers?page=1&page_size=2", headers=headers)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is True
    assert len(json_data["data"]["items"]) == 2
    assert json_data["data"]["page"] == 1
    assert json_data["data"]["page_size"] == 2
    assert json_data["data"]["total"] >= 3
    assert json_data["data"]["total_pages"] >= 2


def test_get_manager_detail_success(client, db_session):
    """Admin can view detailed manager profile."""
    admin_user = User(
        email="admin_detail@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Admin Detail",
        role=UserRole.ADMIN.value,
        is_active=True,
    )
    db_session.add(admin_user)

    mgr_user = User(
        email="target_mgr@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Target Manager",
        role=UserRole.MANAGER.value,
        is_active=True,
    )
    db_session.add(mgr_user)
    db_session.commit()

    mgr_profile = Manager(user_id=mgr_user.id, department="DevOps", phone="+91-1111111111")
    db_session.add(mgr_profile)
    db_session.commit()

    token = create_access_token(subject=admin_user.id, extra_claims={"role": "ADMIN"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get(f"/api/v1/admin/managers/{mgr_profile.id}", headers=headers)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["id"] == mgr_profile.id
    assert json_data["data"]["department"] == "DevOps"
    assert json_data["data"]["user"]["email"] == "target_mgr@test.com"


def test_get_manager_detail_not_found(client, db_session):
    """Requesting non-existent manager ID returns HTTP 404 Not Found."""
    admin_user = User(
        email="admin_nf@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Admin NF",
        role=UserRole.ADMIN.value,
        is_active=True,
    )
    db_session.add(admin_user)
    db_session.commit()

    token = create_access_token(subject=admin_user.id, extra_claims={"role": "ADMIN"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/admin/managers/99999", headers=headers)
    assert response.status_code == 404
    json_data = response.json()
    assert json_data["error_code"] == "MANAGER_NOT_FOUND"


def test_activate_manager(client, db_session):
    """Admin can activate an inactive manager."""
    admin_user = User(
        email="admin_act@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Admin Act",
        role=UserRole.ADMIN.value,
        is_active=True,
    )
    mgr_user = User(
        email="inactive_mgr_target@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Inactive Mgr",
        role=UserRole.MANAGER.value,
        is_active=False,
    )
    db_session.add_all([admin_user, mgr_user])
    db_session.commit()

    mgr_profile = Manager(user_id=mgr_user.id, department="QA")
    db_session.add(mgr_profile)
    db_session.commit()

    token = create_access_token(subject=admin_user.id, extra_claims={"role": "ADMIN"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.patch(f"/api/v1/admin/managers/{mgr_profile.id}/activate", headers=headers)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["user"]["is_active"] is True


def test_deactivate_manager(client, db_session):
    """Admin can deactivate an active manager."""
    admin_user = User(
        email="admin_deact@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Admin Deact",
        role=UserRole.ADMIN.value,
        is_active=True,
    )
    mgr_user = User(
        email="active_mgr_target@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Active Mgr",
        role=UserRole.MANAGER.value,
        is_active=True,
    )
    db_session.add_all([admin_user, mgr_user])
    db_session.commit()

    mgr_profile = Manager(user_id=mgr_user.id, department="Security")
    db_session.add(mgr_profile)
    db_session.commit()

    token = create_access_token(subject=admin_user.id, extra_claims={"role": "ADMIN"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.patch(f"/api/v1/admin/managers/{mgr_profile.id}/deactivate", headers=headers)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["user"]["is_active"] is False


def test_deactivated_manager_cannot_login(client, db_session):
    """Deactivated manager cannot authenticate and receives HTTP 401 Unauthorized."""
    admin_user = User(
        email="admin_block@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Admin Block",
        role=UserRole.ADMIN.value,
        is_active=True,
    )
    mgr_user = User(
        email="blocked_mgr@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Blocked Mgr",
        role=UserRole.MANAGER.value,
        is_active=True,
    )
    db_session.add_all([admin_user, mgr_user])
    db_session.commit()

    mgr_profile = Manager(user_id=mgr_user.id, department="Sales")
    db_session.add(mgr_profile)
    db_session.commit()

    admin_token = create_access_token(subject=admin_user.id, extra_claims={"role": "ADMIN"})
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # Deactivate manager
    deact_res = client.patch(f"/api/v1/admin/managers/{mgr_profile.id}/deactivate", headers=admin_headers)
    assert deact_res.status_code == 200

    # Attempt login as deactivated manager
    login_res = client.post(
        "/api/v1/auth/login",
        json={
            "email": "blocked_mgr@test.com",
            "password": "SecurePass123!",
        },
    )
    assert login_res.status_code == 401
    assert login_res.json()["error_code"] == "ACCOUNT_INACTIVE"
