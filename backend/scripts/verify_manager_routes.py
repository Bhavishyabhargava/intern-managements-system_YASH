import os
import sys

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy.orm import Session
from app.database.session import SessionLocal
from app.models.user import User
from app.services.manager_service import ManagerService
from app.services.project_service import ProjectService
from app.services.task_service import TaskService
from app.services.dashboard_service import DashboardService


def verify_manager_services():
    print("\n" + "="*60)
    print("🧪 VERIFYING MANAGER SERVICES & ENDPOINT HANDLERS")
    print("="*60)

    db: Session = SessionLocal()
    try:
        manager_user = db.query(User).filter(User.role == "MANAGER").first()
        if not manager_user:
            print("⚠️ No manager in database to test with.")
            return

        print(f"✅ Testing with Manager User: {manager_user.full_name} ({manager_user.email})")

        # 1. Test Dashboard
        dash = DashboardService.get_manager_dashboard(db, manager_user)
        print(f"✅ Dashboard Data fetched: Interns Count = {dash.interns_count}, Projects = {dash.active_projects_count}")

        # 2. Test List Interns
        interns_data = ManagerService.list_interns(db, manager_user, page=1, page_size=100)
        print(f"✅ List Interns fetched: {len(interns_data.items)} items (total: {interns_data.total})")

        # 3. Test List Projects
        projects_data = ProjectService.list_projects(db, manager_user, page=1, page_size=100)
        print(f"✅ List Projects fetched: {len(projects_data.items)} items (total: {projects_data.total})")

        # 4. Test List Tasks
        tasks_data = TaskService.list_tasks_manager(db, manager_user, page=1, page_size=10)
        print(f"✅ List Tasks fetched: {len(tasks_data.items)} items (total: {tasks_data.total})")

        print("\n🎉 ALL MANAGER SERVICES & QUERIES ARE WORKING FLAWLESSLY WITH ZERO ERRORS!")
    finally:
        db.close()


if __name__ == "__main__":
    verify_manager_services()
