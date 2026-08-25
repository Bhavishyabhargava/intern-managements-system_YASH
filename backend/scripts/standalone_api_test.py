"""
In-Process API Endpoint Verification Suite for Intern Management System (IMS).
Uses FastAPI TestClient to test all 38 API endpoints in-memory without external sub-processes.
"""

import sys
import unittest
from datetime import datetime, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database.base import Base
from app.core.dependencies import get_db
from app.core.security import create_access_token, hash_password
from app.models.user import User, Admin, Manager, Intern
from app.models.project import Project
from app.models.task import Task
from app.models.attendance import Attendance
from app.models.leave import LeaveRequest
from app.models.activity_log import ActivityLog
from app.models.notification import Notification

# Setup In-Memory SQLite Database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


class IMSEndpointTestCase(unittest.TestCase):
    def setUp(self):
        Base.metadata.create_all(bind=engine)
        self.client = TestClient(app)
        self.db = TestingSessionLocal()

    def tearDown(self):
        self.db.close()
        Base.metadata.drop_all(bind=engine)

    # -------------------------------------------------------------
    # 1. Health Endpoints
    # -------------------------------------------------------------
    def test_01_health_check(self):
        res1 = self.client.get("/health")
        self.assertEqual(res1.status_code, 200)
        self.assertTrue(res1.json()["success"])

        res2 = self.client.get("/api/v1/health")
        self.assertEqual(res2.status_code, 200)
        self.assertTrue(res2.json()["success"])

    # -------------------------------------------------------------
    # 2. Authentication Endpoints
    # -------------------------------------------------------------
    def test_02_auth_register_and_login(self):
        # Register Intern
        res_reg = self.client.post(
            "/api/v1/auth/register",
            json={
                "email": "test_intern@ims.com",
                "password": "SecurePass123!",
                "full_name": "Test Intern",
                "role": "INTERN",
            },
        )
        self.assertEqual(res_reg.status_code, 201)
        self.assertEqual(res_reg.json()["data"]["role"], "INTERN")

        # Login Intern
        res_login = self.client.post(
            "/api/v1/auth/login",
            json={
                "email": "test_intern@ims.com",
                "password": "SecurePass123!",
            },
        )
        self.assertEqual(res_login.status_code, 200)
        token = res_login.json()["data"]["access_token"]

        # Fetch Profile /auth/me
        res_me = self.client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"},
        )
        self.assertEqual(res_me.status_code, 200)
        self.assertEqual(res_me.json()["data"]["email"], "test_intern@ims.com")

    # -------------------------------------------------------------
    # 3. Admin Endpoints
    # -------------------------------------------------------------
    def test_03_admin_workflows(self):
        # Create Admin
        admin_user = User(
            email="admin@ims.com",
            password_hash=hash_password("AdminPass123!"),
            full_name="System Admin",
            role="ADMIN",
            is_active=True,
        )
        self.db.add(admin_user)
        self.db.commit()

        token = create_access_token(subject=admin_user.id, extra_claims={"role": "ADMIN"})
        headers = {"Authorization": f"Bearer {token}"}

        # Admin Dashboard
        res_dash = self.client.get("/api/v1/admin/dashboard", headers=headers)
        self.assertEqual(res_dash.status_code, 200)

        # Admin Create Manager
        res_create_mgr = self.client.post(
            "/api/v1/admin/managers",
            headers=headers,
            json={
                "email": "mgr1@ims.com",
                "full_name": "Manager One",
                "department": "Engineering",
                "phone": "+91-9876543210",
            },
        )
        self.assertEqual(res_create_mgr.status_code, 201)
        mgr_id = res_create_mgr.json()["data"]["id"]

        # List Managers
        res_list_mgr = self.client.get("/api/v1/admin/managers?page=1&page_size=10", headers=headers)
        self.assertEqual(res_list_mgr.status_code, 200)
        self.assertGreaterEqual(res_list_mgr.json()["data"]["total"], 1)

        # Get Manager Detail
        res_detail_mgr = self.client.get(f"/api/v1/admin/managers/{mgr_id}", headers=headers)
        self.assertEqual(res_detail_mgr.status_code, 200)

        # Activate Manager
        res_act = self.client.patch(f"/api/v1/admin/managers/{mgr_id}/activate", headers=headers)
        self.assertEqual(res_act.status_code, 200)
        self.assertTrue(res_act.json()["data"]["user"]["is_active"])

        # Deactivate Manager
        res_deact = self.client.patch(f"/api/v1/admin/managers/{mgr_id}/deactivate", headers=headers)
        self.assertEqual(res_deact.status_code, 200)
        self.assertFalse(res_deact.json()["data"]["user"]["is_active"])

        # Audit Logs
        res_audit = self.client.get("/api/v1/admin/audit-logs", headers=headers)
        self.assertEqual(res_audit.status_code, 200)

    # -------------------------------------------------------------
    # 4. Manager & Project & Task & Attendance & Leave Endpoints
    # -------------------------------------------------------------
    def test_04_manager_and_intern_full_workflow(self):
        # 1. Setup Active Manager
        mgr_user = User(email="mgr_main@ims.com", password_hash=hash_password("Pass123!"), full_name="Main Manager", role="MANAGER", is_active=True)
        self.db.add(mgr_user)
        self.db.commit()
        mgr_profile = Manager(user_id=mgr_user.id, department="Development")
        self.db.add(mgr_profile)
        self.db.commit()

        mgr_token = create_access_token(subject=mgr_user.id, extra_claims={"role": "MANAGER"})
        mgr_headers = {"Authorization": f"Bearer {mgr_token}"}

        # Manager View Profile
        res_mgr_prof = self.client.get("/api/v1/manager/profile", headers=mgr_headers)
        self.assertEqual(res_mgr_prof.status_code, 200)

        # Manager Register Intern
        res_reg_int = self.client.post(
            "/api/v1/manager/interns",
            headers=mgr_headers,
            json={
                "email": "assigned_intern@ims.com",
                "password": "Pass123!",
                "full_name": "Assigned Intern",
                "college": "Stanford",
                "major": "CS",
            },
        )
        self.assertEqual(res_reg_int.status_code, 201)
        intern_id = res_reg_int.json()["data"]["id"]
        intern_user_id = res_reg_int.json()["data"]["user"]["id"]

        # Manager List Interns
        res_list_int = self.client.get("/api/v1/manager/interns", headers=mgr_headers)
        self.assertEqual(res_list_int.status_code, 200)

        # Manager Get Intern Detail
        res_int_det = self.client.get(f"/api/v1/manager/interns/{intern_id}", headers=mgr_headers)
        self.assertEqual(res_int_det.status_code, 200)

        # Manager Update Intern Profile
        res_upd_int = self.client.patch(
            f"/api/v1/manager/interns/{intern_id}",
            headers=mgr_headers,
            json={"college": "MIT"},
        )
        self.assertEqual(res_upd_int.status_code, 200)
        self.assertEqual(res_upd_int.json()["data"]["college"], "MIT")

        # 2. Manager Project CRUD (Phase 13)
        res_create_proj = self.client.post(
            "/api/v1/manager/projects",
            headers=mgr_headers,
            json={"name": "Alpha Project", "description": "Core Engine", "status": "ACTIVE"},
        )
        self.assertEqual(res_create_proj.status_code, 201)
        proj_id = res_create_proj.json()["data"]["id"]

        res_list_proj = self.client.get("/api/v1/manager/projects", headers=mgr_headers)
        self.assertEqual(res_list_proj.status_code, 200)

        res_det_proj = self.client.get(f"/api/v1/manager/projects/{proj_id}", headers=mgr_headers)
        self.assertEqual(res_det_proj.status_code, 200)

        res_upd_proj = self.client.patch(
            f"/api/v1/manager/projects/{proj_id}",
            headers=mgr_headers,
            json={"status": "COMPLETED"},
        )
        self.assertEqual(res_upd_proj.status_code, 200)

        # 3. Manager Task CRUD (Phase 14)
        res_create_task = self.client.post(
            "/api/v1/manager/tasks",
            headers=mgr_headers,
            json={
                "project_id": proj_id,
                "intern_id": intern_id,
                "title": "Implement Feature X",
                "priority": "HIGH",
            },
        )
        self.assertEqual(res_create_task.status_code, 201)
        task_id = res_create_task.json()["data"]["id"]

        res_list_tasks_mgr = self.client.get("/api/v1/manager/tasks", headers=mgr_headers)
        self.assertEqual(res_list_tasks_mgr.status_code, 200)

        res_upd_task_mgr = self.client.patch(
            f"/api/v1/manager/tasks/{task_id}",
            headers=mgr_headers,
            json={"priority": "MEDIUM"},
        )
        self.assertEqual(res_upd_task_mgr.status_code, 200)

        # 4. Intern Workflows (Tasks, Attendance, Leaves, Notifications)
        intern_token = create_access_token(subject=intern_user_id, extra_claims={"role": "INTERN"})
        intern_headers = {"Authorization": f"Bearer {intern_token}"}

        # Intern Task View & Progress Update
        res_int_tasks = self.client.get("/api/v1/intern/tasks", headers=intern_headers)
        self.assertEqual(res_int_tasks.status_code, 200)

        res_int_task_det = self.client.get(f"/api/v1/intern/tasks/{task_id}", headers=intern_headers)
        self.assertEqual(res_int_task_det.status_code, 200)

        res_int_task_upd = self.client.patch(
            f"/api/v1/intern/tasks/{task_id}",
            headers=intern_headers,
            json={"progress": 80, "status": "IN_PROGRESS"},
        )
        self.assertEqual(res_int_task_upd.status_code, 200)

        # Intern Attendance (Check-in & Check-out)
        res_ci = self.client.post("/api/v1/intern/attendance", headers=intern_headers, json={"action": "check_in"})
        self.assertEqual(res_ci.status_code, 200)

        res_co = self.client.post("/api/v1/intern/attendance", headers=intern_headers, json={"action": "check_out"})
        self.assertEqual(res_co.status_code, 200)

        res_att_hist = self.client.get("/api/v1/intern/attendance", headers=intern_headers)
        self.assertEqual(res_att_hist.status_code, 200)

        # Manager View Intern Attendance
        res_mgr_int_att = self.client.get(f"/api/v1/manager/interns/{intern_id}/attendance", headers=mgr_headers)
        self.assertEqual(res_mgr_int_att.status_code, 200)

        # Intern Apply Leave
        today = datetime.utcnow().date()
        res_apply_leave = self.client.post(
            "/api/v1/intern/leaves",
            headers=intern_headers,
            json={
                "start_date": today.strftime("%Y-%m-%d"),
                "end_date": (today + timedelta(days=1)).strftime("%Y-%m-%d"),
                "reason": "Personal Leave",
            },
        )
        self.assertEqual(res_apply_leave.status_code, 201)
        leave_id = res_apply_leave.json()["data"]["id"]

        res_int_leaves = self.client.get("/api/v1/intern/leaves", headers=intern_headers)
        self.assertEqual(res_int_leaves.status_code, 200)

        # Manager List & Process Leave
        res_mgr_leaves = self.client.get("/api/v1/manager/leaves", headers=mgr_headers)
        self.assertEqual(res_mgr_leaves.status_code, 200)

        res_proc_leave = self.client.patch(
            f"/api/v1/manager/leaves/{leave_id}",
            headers=mgr_headers,
            json={"status": "APPROVED"},
        )
        self.assertEqual(res_proc_leave.status_code, 200)
        self.assertEqual(res_proc_leave.json()["data"]["status"], "APPROVED")

        # Dashboards
        res_mgr_dash = self.client.get("/api/v1/manager/dashboard", headers=mgr_headers)
        self.assertEqual(res_mgr_dash.status_code, 200)

        res_int_dash = self.client.get("/api/v1/intern/dashboard", headers=intern_headers)
        self.assertEqual(res_int_dash.status_code, 200)

        # Notifications
        notif = Notification(user_id=intern_user_id, title="Test Notif", message="Hello")
        self.db.add(notif)
        self.db.commit()

        res_notif_list = self.client.get("/api/v1/notifications", headers=intern_headers)
        self.assertEqual(res_notif_list.status_code, 200)

        res_notif_read = self.client.patch(f"/api/v1/notifications/{notif.id}/read", headers=intern_headers)
        self.assertEqual(res_notif_read.status_code, 200)
        self.assertTrue(res_notif_read.json()["data"]["is_read"])

        # Manager Delete Project
        res_del_proj = self.client.delete(f"/api/v1/manager/projects/{proj_id}", headers=mgr_headers)
        self.assertEqual(res_del_proj.status_code, 200)


def run_verification():
    suite = unittest.TestLoader().loadTestsFromTestCase(IMSEndpointTestCase)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_verification()
    sys.exit(0 if success else 1)
