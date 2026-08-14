from app.core.security import create_access_token, hash_password
from app.models.user import Intern, Manager, User
from app.utils.constants import UserRole


def test_register_intern_success(client, db_session):
    """Manager can register intern, returning 201 Created with role INTERN and is_active=True."""
    manager_user = User(
        email="mgr_reg@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Manager Reg",
        role=UserRole.MANAGER.value,
        is_active=True,
    )
    db_session.add(manager_user)
    db_session.commit()

    manager_profile = Manager(user_id=manager_user.id, department="Engineering")
    db_session.add(manager_profile)
    db_session.commit()

    token = create_access_token(subject=manager_user.id, extra_claims={"role": "MANAGER"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/v1/manager/interns",
        headers=headers,
        json={
            "email": "new_intern@test.com",
            "password": "SecurePass123!",
            "full_name": "Jane Intern",
            "college": "MIT",
            "major": "Computer Science",
        },
    )
    assert response.status_code == 201
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["college"] == "MIT"
    assert json_data["data"]["major"] == "Computer Science"
    assert json_data["data"]["manager_id"] == manager_profile.id
    assert json_data["data"]["user"]["role"] == "INTERN"
    assert json_data["data"]["user"]["is_active"] is True


def test_register_intern_not_manager(client, db_session):
    """Non-manager (e.g. Intern) cannot register intern and gets HTTP 403 Forbidden."""
    intern_user = User(
        email="intern_actor@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Intern Actor",
        role=UserRole.INTERN.value,
        is_active=True,
    )
    db_session.add(intern_user)
    db_session.commit()

    token = create_access_token(subject=intern_user.id, extra_claims={"role": "INTERN"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/v1/manager/interns",
        headers=headers,
        json={
            "email": "forbidden_intern@test.com",
            "password": "SecurePass123!",
            "full_name": "Forbidden Intern",
            "college": "Stanford",
            "major": "Electrical Engineering",
        },
    )
    assert response.status_code == 403


def test_register_intern_duplicate_email(client, db_session):
    """Attempting to register intern with duplicate email returns HTTP 400 Bad Request."""
    manager_user = User(
        email="mgr_dup@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Manager Dup",
        role=UserRole.MANAGER.value,
        is_active=True,
    )
    db_session.add(manager_user)
    db_session.commit()

    manager_profile = Manager(user_id=manager_user.id, department="Product")
    db_session.add(manager_profile)
    db_session.commit()

    token = create_access_token(subject=manager_user.id, extra_claims={"role": "MANAGER"})
    headers = {"Authorization": f"Bearer {token}"}

    payload = {
        "email": "dup_intern@test.com",
        "password": "SecurePass123!",
        "full_name": "Duplicate Intern",
        "college": "MIT",
        "major": "CS",
    }
    first_res = client.post("/api/v1/manager/interns", headers=headers, json=payload)
    assert first_res.status_code == 201

    second_res = client.post("/api/v1/manager/interns", headers=headers, json=payload)
    assert second_res.status_code == 400
    json_data = second_res.json()
    assert json_data["error_code"] == "EMAIL_EXISTS"


def test_get_manager_profile(client, db_session):
    """Manager can view own profile."""
    manager_user = User(
        email="profile_mgr@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Profile Manager",
        role=UserRole.MANAGER.value,
        is_active=True,
    )
    db_session.add(manager_user)
    db_session.commit()

    manager_profile = Manager(user_id=manager_user.id, department="AI Research", phone="+1-555-0199")
    db_session.add(manager_profile)
    db_session.commit()

    token = create_access_token(subject=manager_user.id, extra_claims={"role": "MANAGER"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/manager/profile", headers=headers)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["department"] == "AI Research"
    assert json_data["data"]["user"]["email"] == "profile_mgr@test.com"


def test_list_assigned_interns(client, db_session):
    """Manager can list assigned interns with pagination."""
    mgr_user = User(
        email="lister_mgr@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Lister Manager",
        role=UserRole.MANAGER.value,
        is_active=True,
    )
    db_session.add(mgr_user)
    db_session.commit()

    mgr_profile = Manager(user_id=mgr_user.id, department="Data Science")
    db_session.add(mgr_profile)
    db_session.commit()

    token = create_access_token(subject=mgr_user.id, extra_claims={"role": "MANAGER"})
    headers = {"Authorization": f"Bearer {token}"}

    # Register 2 interns for this manager
    for i in range(1, 3):
        u = User(
            email=f"assigned_intern_{i}@test.com",
            password_hash=hash_password("SecurePass123!"),
            full_name=f"Assigned Intern {i}",
            role=UserRole.INTERN.value,
            is_active=True,
        )
        db_session.add(u)
        db_session.commit()

        intern_profile = Intern(user_id=u.id, manager_id=mgr_profile.id, college="Harvard", major="Data")
        db_session.add(intern_profile)
        db_session.commit()

    response = client.get("/api/v1/manager/interns?page=1&page_size=10", headers=headers)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["total"] == 2
    assert len(json_data["data"]["items"]) == 2


def test_get_intern_detail_ownership(client, db_session):
    """Manager can view own assigned intern, but is blocked from viewing another manager's intern (404)."""
    # Manager 1
    mgr1 = User(email="mgr1@test.com", password_hash=hash_password("123"), full_name="M1", role="MANAGER", is_active=True)
    db_session.add(mgr1)
    db_session.commit()
    p1 = Manager(user_id=mgr1.id, department="D1")
    db_session.add(p1)

    # Manager 2
    mgr2 = User(email="mgr2@test.com", password_hash=hash_password("123"), full_name="M2", role="MANAGER", is_active=True)
    db_session.add(mgr2)
    db_session.commit()
    p2 = Manager(user_id=mgr2.id, department="D2")
    db_session.add(p2)
    db_session.commit()

    # Intern assigned to Manager 2
    u_int = User(email="int2@test.com", password_hash=hash_password("123"), full_name="I2", role="INTERN", is_active=True)
    db_session.add(u_int)
    db_session.commit()
    intern2 = Intern(user_id=u_int.id, manager_id=p2.id, college="C2", major="M2")
    db_session.add(intern2)
    db_session.commit()

    # Token for Manager 1
    t1 = create_access_token(subject=mgr1.id, extra_claims={"role": "MANAGER"})
    h1 = {"Authorization": f"Bearer {t1}"}

    # Manager 1 attempts to view Manager 2's intern -> returns 404
    res = client.get(f"/api/v1/manager/interns/{intern2.id}", headers=h1)
    assert res.status_code == 404


def test_update_intern(client, db_session):
    """Manager can update assigned intern details."""
    mgr = User(email="upd_mgr@test.com", password_hash=hash_password("123"), full_name="Upd Mgr", role="MANAGER", is_active=True)
    db_session.add(mgr)
    db_session.commit()
    p = Manager(user_id=mgr.id, department="Web")
    db_session.add(p)
    db_session.commit()

    u_int = User(email="upd_int@test.com", password_hash=hash_password("123"), full_name="Old Name", role="INTERN", is_active=True)
    db_session.add(u_int)
    db_session.commit()
    intern = Intern(user_id=u_int.id, manager_id=p.id, college="Old College", major="Old Major")
    db_session.add(intern)
    db_session.commit()

    token = create_access_token(subject=mgr.id, extra_claims={"role": "MANAGER"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.patch(
        f"/api/v1/manager/interns/{intern.id}",
        headers=headers,
        json={
            "full_name": "New Name",
            "college": "New College",
            "major": "New Major",
        },
    )
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["user"]["full_name"] == "New Name"
    assert json_data["data"]["college"] == "New College"
    assert json_data["data"]["major"] == "New Major"
