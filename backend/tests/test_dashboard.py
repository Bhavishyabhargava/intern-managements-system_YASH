from datetime import datetime
from app.core.security import create_access_token, hash_password
from app.models.attendance import Attendance
from app.models.leave import LeaveRequest
from app.models.project import Project
from app.models.task import Task
from app.models.user import Admin, Intern, Manager, User


def test_get_admin_dashboard(client, db_session):
    """Admin can retrieve system-wide platform statistics."""
    admin_user = User(
        email="dash_admin@test.com",
        password_hash=hash_password("123"),
        full_name="Dash Admin",
        role="ADMIN",
        is_active=True,
    )
    db_session.add(admin_user)
    db_session.commit()
    admin_profile = Admin(user_id=admin_user.id)
    db_session.add(admin_profile)
    db_session.commit()

    token = create_access_token(subject=admin_user.id, extra_claims={"role": "ADMIN"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/admin/dashboard", headers=headers)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is True
    assert "total_users" in json_data["data"]
    assert "total_managers" in json_data["data"]
    assert "total_interns" in json_data["data"]
    assert "total_projects" in json_data["data"]
    assert "total_tasks" in json_data["data"]


def test_get_manager_dashboard(client, db_session):
    """Manager can retrieve department supervision summary metrics."""
    mgr_user = User(
        email="dash_mgr@test.com",
        password_hash=hash_password("123"),
        full_name="Dash Mgr",
        role="MANAGER",
        is_active=True,
    )
    db_session.add(mgr_user)
    db_session.commit()
    mgr = Manager(user_id=mgr_user.id, department="AI")
    db_session.add(mgr)
    db_session.commit()

    # Add 1 Intern
    i_user = User(email="dash_int@test.com", password_hash=hash_password("123"), full_name="Dash Intern", role="INTERN", is_active=True)
    db_session.add(i_user)
    db_session.commit()
    intern = Intern(user_id=i_user.id, manager_id=mgr.id, college="MIT", major="CS")
    db_session.add(intern)
    db_session.commit()

    # Add 1 Project
    project = Project(manager_id=mgr.id, name="Dash Proj", status="ACTIVE")
    db_session.add(project)
    db_session.commit()

    # Add 1 Task
    task = Task(project_id=project.id, intern_id=intern.id, title="Dash Task", status="IN_PROGRESS")
    db_session.add(task)
    db_session.commit()

    token = create_access_token(subject=mgr_user.id, extra_claims={"role": "MANAGER"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/manager/dashboard", headers=headers)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["interns_count"] == 1
    assert json_data["data"]["projects_count"] == 1
    assert json_data["data"]["tasks_summary"]["in_progress"] == 1


def test_get_intern_dashboard(client, db_session):
    """Intern can retrieve personal task and attendance progress statistics."""
    mgr_user = User(email="dash_int_mgr@test.com", password_hash=hash_password("123"), full_name="Mgr", role="MANAGER", is_active=True)
    db_session.add(mgr_user)
    db_session.commit()
    mgr = Manager(user_id=mgr_user.id, department="Dev")
    db_session.add(mgr)
    db_session.commit()

    i_user = User(email="dash_intern_me@test.com", password_hash=hash_password("123"), full_name="Intern Me", role="INTERN", is_active=True)
    db_session.add(i_user)
    db_session.commit()
    intern = Intern(user_id=i_user.id, manager_id=mgr.id, college="MIT", major="CS")
    db_session.add(intern)
    db_session.commit()

    project = Project(manager_id=mgr.id, name="Project Dash")
    db_session.add(project)
    db_session.commit()

    task = Task(project_id=project.id, intern_id=intern.id, title="Task Me", status="IN_PROGRESS", progress=50)
    db_session.add(task)
    db_session.commit()

    today_date = datetime.utcnow().date()
    attendance = Attendance(intern_id=intern.id, date=today_date, status="HALF_DAY")
    db_session.add(attendance)
    db_session.commit()

    token = create_access_token(subject=i_user.id, extra_claims={"role": "INTERN"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/intern/dashboard", headers=headers)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["assigned_tasks_count"] == 1
    assert json_data["data"]["overall_task_progress_percentage"] == 50.0
    assert json_data["data"]["today_attendance_status"] == "HALF_DAY"
