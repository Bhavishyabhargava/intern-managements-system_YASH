from app.core.security import create_access_token, hash_password
from app.models.project import Project
from app.models.user import Intern, Manager, User
from app.utils.constants import UserRole


def test_manager_create_and_assign_task(client, db_session):
    """Manager creates task in project and assigns it to an intern."""
    # Manager
    m_user = User(email="tm_mgr@test.com", password_hash=hash_password("123"), full_name="TM Mgr", role="MANAGER", is_active=True)
    db_session.add(m_user)
    db_session.commit()
    mgr = Manager(user_id=m_user.id, department="Dev")
    db_session.add(mgr)
    db_session.commit()

    # Intern under Manager
    i_user = User(email="tm_int@test.com", password_hash=hash_password("123"), full_name="TM Intern", role="INTERN", is_active=True)
    db_session.add(i_user)
    db_session.commit()
    intern = Intern(user_id=i_user.id, manager_id=mgr.id, college="MIT", major="CS")
    db_session.add(intern)
    db_session.commit()

    # Project owned by Manager
    project = Project(manager_id=mgr.id, name="IMS Task Module")
    db_session.add(project)
    db_session.commit()

    token = create_access_token(subject=m_user.id, extra_claims={"role": "MANAGER"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/v1/manager/tasks",
        headers=headers,
        json={
            "project_id": project.id,
            "intern_id": intern.id,
            "title": "Build Task Endpoints",
            "description": "Create FastAPI endpoints for task creation",
            "priority": "HIGH",
        },
    )
    assert response.status_code == 201
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["title"] == "Build Task Endpoints"
    assert json_data["data"]["status"] == "TODO"
    assert json_data["data"]["progress"] == 0
    assert json_data["data"]["intern_id"] == intern.id


def test_intern_view_assigned_tasks(client, db_session):
    """Intern can view assigned tasks."""
    m_user = User(email="int_view_mgr@test.com", password_hash=hash_password("123"), full_name="Mgr", role="MANAGER", is_active=True)
    db_session.add(m_user)
    db_session.commit()
    mgr = Manager(user_id=m_user.id, department="Dev")
    db_session.add(mgr)
    db_session.commit()

    i_user = User(email="int_view@test.com", password_hash=hash_password("123"), full_name="Intern", role="INTERN", is_active=True)
    db_session.add(i_user)
    db_session.commit()
    intern = Intern(user_id=i_user.id, manager_id=mgr.id, college="MIT", major="CS")
    db_session.add(intern)
    db_session.commit()

    project = Project(manager_id=mgr.id, name="Project Alpha")
    db_session.add(project)
    db_session.commit()

    # Manager creates task assigned to Intern
    mgr_token = create_access_token(subject=m_user.id, extra_claims={"role": "MANAGER"})
    client.post(
        "/api/v1/manager/tasks",
        headers={"Authorization": f"Bearer {mgr_token}"},
        json={"project_id": project.id, "intern_id": intern.id, "title": "Task 1"},
    )

    intern_token = create_access_token(subject=i_user.id, extra_claims={"role": "INTERN"})
    headers = {"Authorization": f"Bearer {intern_token}"}

    response = client.get("/api/v1/intern/tasks", headers=headers)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["total"] == 1
    assert json_data["data"]["items"][0]["title"] == "Task 1"


def test_intern_update_progress_success(client, db_session):
    """Intern can update progress from 0% to 50%."""
    m_user = User(email="prog_mgr@test.com", password_hash=hash_password("123"), full_name="Mgr", role="MANAGER", is_active=True)
    db_session.add(m_user)
    db_session.commit()
    mgr = Manager(user_id=m_user.id, department="Dev")
    db_session.add(mgr)
    db_session.commit()

    i_user = User(email="prog_int@test.com", password_hash=hash_password("123"), full_name="Intern", role="INTERN", is_active=True)
    db_session.add(i_user)
    db_session.commit()
    intern = Intern(user_id=i_user.id, manager_id=mgr.id, college="MIT", major="CS")
    db_session.add(intern)
    db_session.commit()

    project = Project(manager_id=mgr.id, name="Project Beta")
    db_session.add(project)
    db_session.commit()

    mgr_token = create_access_token(subject=m_user.id, extra_claims={"role": "MANAGER"})
    create_res = client.post(
        "/api/v1/manager/tasks",
        headers={"Authorization": f"Bearer {mgr_token}"},
        json={"project_id": project.id, "intern_id": intern.id, "title": "Task Beta"},
    )
    task_id = create_res.json()["data"]["id"]

    intern_token = create_access_token(subject=i_user.id, extra_claims={"role": "INTERN"})
    headers = {"Authorization": f"Bearer {intern_token}"}

    update_res = client.patch(
        f"/api/v1/intern/tasks/{task_id}",
        headers=headers,
        json={"progress": 50, "status": "IN_PROGRESS"},
    )
    assert update_res.status_code == 200
    json_data = update_res.json()
    assert json_data["data"]["progress"] == 50
    assert json_data["data"]["status"] == "IN_PROGRESS"


def test_intern_cannot_decrease_progress(client, db_session):
    """Intern attempting to decrease progress percentage receives HTTP 400 Bad Request."""
    m_user = User(email="dec_mgr@test.com", password_hash=hash_password("123"), full_name="Mgr", role="MANAGER", is_active=True)
    db_session.add(m_user)
    db_session.commit()
    mgr = Manager(user_id=m_user.id, department="Dev")
    db_session.add(mgr)
    db_session.commit()

    i_user = User(email="dec_int@test.com", password_hash=hash_password("123"), full_name="Intern", role="INTERN", is_active=True)
    db_session.add(i_user)
    db_session.commit()
    intern = Intern(user_id=i_user.id, manager_id=mgr.id, college="MIT", major="CS")
    db_session.add(intern)
    db_session.commit()

    project = Project(manager_id=mgr.id, name="Project Gamma")
    db_session.add(project)
    db_session.commit()

    mgr_token = create_access_token(subject=m_user.id, extra_claims={"role": "MANAGER"})
    create_res = client.post(
        "/api/v1/manager/tasks",
        headers={"Authorization": f"Bearer {mgr_token}"},
        json={"project_id": project.id, "intern_id": intern.id, "title": "Task Gamma"},
    )
    task_id = create_res.json()["data"]["id"]

    intern_token = create_access_token(subject=i_user.id, extra_claims={"role": "INTERN"})
    headers = {"Authorization": f"Bearer {intern_token}"}

    # Set progress to 60%
    client.patch(f"/api/v1/intern/tasks/{task_id}", headers=headers, json={"progress": 60})

    # Attempt to decrease to 30% -> 400 Bad Request
    dec_res = client.patch(f"/api/v1/intern/tasks/{task_id}", headers=headers, json={"progress": 30})
    assert dec_res.status_code == 400
    assert dec_res.json()["error_code"] == "INVALID_PROGRESS"


def test_intern_restricted_status(client, db_session):
    """Intern attempting to set invalid status (e.g. TODO or BLOCKED) receives HTTP 400 Bad Request."""
    m_user = User(email="st_mgr@test.com", password_hash=hash_password("123"), full_name="Mgr", role="MANAGER", is_active=True)
    db_session.add(m_user)
    db_session.commit()
    mgr = Manager(user_id=m_user.id, department="Dev")
    db_session.add(mgr)
    db_session.commit()

    i_user = User(email="st_int@test.com", password_hash=hash_password("123"), full_name="Intern", role="INTERN", is_active=True)
    db_session.add(i_user)
    db_session.commit()
    intern = Intern(user_id=i_user.id, manager_id=mgr.id, college="MIT", major="CS")
    db_session.add(intern)
    db_session.commit()

    project = Project(manager_id=mgr.id, name="Project Delta")
    db_session.add(project)
    db_session.commit()

    mgr_token = create_access_token(subject=m_user.id, extra_claims={"role": "MANAGER"})
    create_res = client.post(
        "/api/v1/manager/tasks",
        headers={"Authorization": f"Bearer {mgr_token}"},
        json={"project_id": project.id, "intern_id": intern.id, "title": "Task Delta"},
    )
    task_id = create_res.json()["data"]["id"]

    intern_token = create_access_token(subject=i_user.id, extra_claims={"role": "INTERN"})
    headers = {"Authorization": f"Bearer {intern_token}"}

    # Attempt to set status to BLOCKED -> 400 Bad Request
    res = client.patch(f"/api/v1/intern/tasks/{task_id}", headers=headers, json={"status": "BLOCKED"})
    assert res.status_code == 400
    assert res.json()["error_code"] == "INVALID_STATUS"
