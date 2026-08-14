from app.core.security import create_access_token, hash_password
from app.models.user import Manager, User
from app.utils.constants import UserRole


def test_create_project_success(client, db_session):
    """Manager can create project, returning 201 Created with status ACTIVE."""
    mgr_user = User(
        email="proj_mgr@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Proj Manager",
        role=UserRole.MANAGER.value,
        is_active=True,
    )
    db_session.add(mgr_user)
    db_session.commit()

    mgr_profile = Manager(user_id=mgr_user.id, department="Engineering")
    db_session.add(mgr_profile)
    db_session.commit()

    token = create_access_token(subject=mgr_user.id, extra_claims={"role": "MANAGER"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/v1/manager/projects",
        headers=headers,
        json={
            "name": "IMS Portal",
            "description": "Enterprise Intern Management Dashboard",
            "status": "ACTIVE",
        },
    )
    assert response.status_code == 201
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["name"] == "IMS Portal"
    assert json_data["data"]["status"] == "ACTIVE"
    assert json_data["data"]["manager_id"] == mgr_profile.id


def test_list_manager_projects(client, db_session):
    """Manager can list owned projects with pagination and status filter."""
    mgr_user = User(
        email="list_proj_mgr@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="List Proj Manager",
        role=UserRole.MANAGER.value,
        is_active=True,
    )
    db_session.add(mgr_user)
    db_session.commit()

    mgr_profile = Manager(user_id=mgr_user.id, department="Product")
    db_session.add(mgr_profile)
    db_session.commit()

    token = create_access_token(subject=mgr_user.id, extra_claims={"role": "MANAGER"})
    headers = {"Authorization": f"Bearer {token}"}

    # Create 2 projects
    client.post("/api/v1/manager/projects", headers=headers, json={"name": "P1", "status": "ACTIVE"})
    client.post("/api/v1/manager/projects", headers=headers, json={"name": "P2", "status": "COMPLETED"})

    response = client.get("/api/v1/manager/projects?page=1&page_size=10", headers=headers)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["total"] == 2

    filtered_res = client.get("/api/v1/manager/projects?status=COMPLETED", headers=headers)
    assert filtered_res.status_code == 200
    assert filtered_res.json()["data"]["total"] == 1
    assert filtered_res.json()["data"]["items"][0]["name"] == "P2"


def test_get_project_detail_ownership(client, db_session):
    """Manager can view owned project, but is blocked from viewing another manager's project (404)."""
    # Manager 1
    m1 = User(email="pm1@test.com", password_hash=hash_password("123"), full_name="PM1", role="MANAGER", is_active=True)
    db_session.add(m1)
    db_session.commit()
    p1 = Manager(user_id=m1.id, department="D1")
    db_session.add(p1)

    # Manager 2
    m2 = User(email="pm2@test.com", password_hash=hash_password("123"), full_name="PM2", role="MANAGER", is_active=True)
    db_session.add(m2)
    db_session.commit()
    p2 = Manager(user_id=m2.id, department="D2")
    db_session.add(p2)
    db_session.commit()

    # Create project owned by Manager 2
    t2 = create_access_token(subject=m2.id, extra_claims={"role": "MANAGER"})
    h2 = {"Authorization": f"Bearer {t2}"}
    create_res = client.post("/api/v1/manager/projects", headers=h2, json={"name": "M2 Project"})
    project_id = create_res.json()["data"]["id"]

    # Manager 1 attempts to view Manager 2's project -> 404
    t1 = create_access_token(subject=m1.id, extra_claims={"role": "MANAGER"})
    h1 = {"Authorization": f"Bearer {t1}"}
    res = client.get(f"/api/v1/manager/projects/{project_id}", headers=h1)
    assert res.status_code == 404


def test_update_project(client, db_session):
    """Manager can update owned project status and attributes."""
    m = User(email="upd_pm@test.com", password_hash=hash_password("123"), full_name="Upd PM", role="MANAGER", is_active=True)
    db_session.add(m)
    db_session.commit()
    p = Manager(user_id=m.id, department="QA")
    db_session.add(p)
    db_session.commit()

    token = create_access_token(subject=m.id, extra_claims={"role": "MANAGER"})
    headers = {"Authorization": f"Bearer {token}"}

    create_res = client.post("/api/v1/manager/projects", headers=headers, json={"name": "Initial Name", "status": "ACTIVE"})
    project_id = create_res.json()["data"]["id"]

    update_res = client.patch(
        f"/api/v1/manager/projects/{project_id}",
        headers=headers,
        json={"name": "Updated Name", "status": "COMPLETED"},
    )
    assert update_res.status_code == 200
    json_data = update_res.json()
    assert json_data["data"]["name"] == "Updated Name"
    assert json_data["data"]["status"] == "COMPLETED"


def test_delete_project(client, db_session):
    """Manager can delete owned project."""
    m = User(email="del_pm@test.com", password_hash=hash_password("123"), full_name="Del PM", role="MANAGER", is_active=True)
    db_session.add(m)
    db_session.commit()
    p = Manager(user_id=m.id, department="Dev")
    db_session.add(p)
    db_session.commit()

    token = create_access_token(subject=m.id, extra_claims={"role": "MANAGER"})
    headers = {"Authorization": f"Bearer {token}"}

    create_res = client.post("/api/v1/manager/projects", headers=headers, json={"name": "Temp Project"})
    project_id = create_res.json()["data"]["id"]

    del_res = client.delete(f"/api/v1/manager/projects/{project_id}", headers=headers)
    assert del_res.status_code == 200

    # Verify project no longer exists
    get_res = client.get(f"/api/v1/manager/projects/{project_id}", headers=headers)
    assert get_res.status_code == 404
