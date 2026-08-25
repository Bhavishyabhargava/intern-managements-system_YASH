from datetime import datetime
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.attendance import Attendance
from app.models.leave import LeaveRequest
from app.models.project import Project
from app.models.task import Task
from app.models.user import Intern, Manager, User
from app.repositories.user import InternRepository, ManagerRepository
from app.schemas.dashboard import AdminDashboardResponse, InternDashboardResponse, ManagerDashboardResponse
from app.utils.constants import AttendanceStatus, LeaveStatus, ProjectStatus, TaskStatus
from app.utils.errors import BadRequestException


class DashboardService:
    """Business Logic Service for System Dashboard Aggregations."""

    @classmethod
    def get_admin_dashboard(cls, db: Session) -> AdminDashboardResponse:
        """Aggregate system-wide platform statistics for Admin."""
        total_users = db.query(User).count()
        total_managers = db.query(Manager).count()
        active_managers = db.query(Manager).join(User, Manager.user_id == User.id).filter(User.is_active == True).count()
        inactive_managers = total_managers - active_managers

        total_interns = db.query(Intern).count()
        total_projects = db.query(Project).count()
        total_tasks = db.query(Task).count()

        return AdminDashboardResponse(
            total_users=total_users,
            total_managers=total_managers,
            active_managers=active_managers,
            inactive_managers=inactive_managers,
            total_interns=total_interns,
            total_projects=total_projects,
            total_tasks=total_tasks,
        )

    @classmethod
    def get_manager_dashboard(cls, db: Session, manager_user: User) -> ManagerDashboardResponse:
        """Aggregate department supervision and project statistics for Manager."""
        manager_profile = ManagerRepository.get_by_user_id(db, user_id=manager_user.id)
        if not manager_profile:
            raise BadRequestException("Manager profile not found", error_code="MANAGER_NOT_FOUND")

        # 1. Interns count (assigned to this manager or unassigned self-registered interns)
        interns_count = db.query(Intern).filter(
            (Intern.manager_id == manager_profile.id) | (Intern.manager_id == None)
        ).count()

        # 2. Projects metrics
        projects_count = db.query(Project).filter(Project.manager_id == manager_profile.id).count()
        active_projects_count = db.query(Project).filter(
            Project.manager_id == manager_profile.id,
            Project.status == ProjectStatus.ACTIVE.value,
        ).count()
        completed_projects_count = db.query(Project).filter(
            Project.manager_id == manager_profile.id,
            Project.status == ProjectStatus.COMPLETED.value,
        ).count()

        # 3. Tasks breakdown for manager's projects
        task_query = db.query(Task).join(Project, Task.project_id == Project.id).filter(Project.manager_id == manager_profile.id)
        tasks_summary = {
            "todo": task_query.filter(Task.status == TaskStatus.TODO.value).count(),
            "in_progress": task_query.filter(Task.status == TaskStatus.IN_PROGRESS.value).count(),
            "completed": task_query.filter(Task.status == TaskStatus.COMPLETED.value).count(),
            "blocked": task_query.filter(Task.status == TaskStatus.BLOCKED.value).count(),
            "overdue": task_query.filter(Task.status == TaskStatus.OVERDUE.value).count(),
        }

        # 4. Today's team attendance summary
        today_date = datetime.utcnow().date()
        att_query = db.query(Attendance).join(Intern, Attendance.intern_id == Intern.id).filter(
            (Intern.manager_id == manager_profile.id) | (Intern.manager_id == None),
            Attendance.date == today_date,
        )
        attendance_today_summary = {
            "present": att_query.filter(Attendance.status == AttendanceStatus.PRESENT.value).count(),
            "half_day": att_query.filter(Attendance.status == AttendanceStatus.HALF_DAY.value).count(),
            "absent": att_query.filter(Attendance.status == AttendanceStatus.ABSENT.value).count(),
            "leave": att_query.filter(Attendance.status == AttendanceStatus.LEAVE.value).count(),
        }

        # 5. Pending leave requests count
        pending_leaves_count = db.query(LeaveRequest).join(Intern, LeaveRequest.intern_id == Intern.id).filter(
            (Intern.manager_id == manager_profile.id) | (Intern.manager_id == None),
            LeaveRequest.status == LeaveStatus.PENDING.value,
        ).count()

        return ManagerDashboardResponse(
            interns_count=interns_count,
            projects_count=projects_count,
            active_projects_count=active_projects_count,
            completed_projects_count=completed_projects_count,
            tasks_summary=tasks_summary,
            attendance_today_summary=attendance_today_summary,
            pending_leaves_count=pending_leaves_count,
        )

    @classmethod
    def get_intern_dashboard(cls, db: Session, intern_user: User) -> InternDashboardResponse:
        """Aggregate personal task progress and attendance metrics for Intern."""
        intern_profile = InternRepository.get_by_user_id(db, user_id=intern_user.id)
        if not intern_profile:
            raise BadRequestException("Intern profile not found", error_code="INTERN_NOT_FOUND")

        # 1. Assigned tasks breakdown
        task_query = db.query(Task).filter(Task.intern_id == intern_profile.id)
        assigned_tasks_count = task_query.count()
        completed_tasks_count = task_query.filter(Task.status == TaskStatus.COMPLETED.value).count()
        in_progress_tasks_count = task_query.filter(Task.status == TaskStatus.IN_PROGRESS.value).count()
        pending_tasks_count = task_query.filter(Task.status == TaskStatus.TODO.value).count()

        avg_progress = db.query(func.avg(Task.progress)).filter(Task.intern_id == intern_profile.id).scalar()
        overall_task_progress_percentage = round(float(avg_progress), 2) if avg_progress is not None else 0.0

        # 2. Attendance history breakdown
        att_query = db.query(Attendance).filter(Attendance.intern_id == intern_profile.id)
        attendance_summary = {
            "present_days": att_query.filter(Attendance.status == AttendanceStatus.PRESENT.value).count(),
            "half_days": att_query.filter(Attendance.status == AttendanceStatus.HALF_DAY.value).count(),
            "absent_days": att_query.filter(Attendance.status == AttendanceStatus.ABSENT.value).count(),
            "leave_days": att_query.filter(Attendance.status == AttendanceStatus.LEAVE.value).count(),
        }

        # 3. Today's attendance status
        today_date = datetime.utcnow().date()
        today_record = att_query.filter(Attendance.date == today_date).first()
        today_attendance_status = today_record.status if today_record else "NOT_MARKED"

        # 4. Manager contact info
        manager_info = None
        if intern_profile.manager_id:
            mgr = db.query(Manager).filter(Manager.id == intern_profile.manager_id).first()
            if mgr and mgr.user:
                manager_info = {
                    "id": mgr.id,
                    "full_name": mgr.user.full_name,
                    "email": mgr.user.email,
                    "department": mgr.department,
                    "phone": mgr.phone,
                }

        return InternDashboardResponse(
            assigned_tasks_count=assigned_tasks_count,
            completed_tasks_count=completed_tasks_count,
            in_progress_tasks_count=in_progress_tasks_count,
            pending_tasks_count=pending_tasks_count,
            overall_task_progress_percentage=overall_task_progress_percentage,
            attendance_summary=attendance_summary,
            today_attendance_status=today_attendance_status,
            manager=manager_info,
        )
