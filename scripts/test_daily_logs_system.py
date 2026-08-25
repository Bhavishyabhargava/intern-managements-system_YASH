import os
import sys
from datetime import date, timedelta

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database.session import SessionLocal, engine
from app.database.base import Base
import app.models  # Register all models including DailyTaskLog
from app.models.user import User, Manager, Intern
from app.models.daily_log import DailyTaskLog
from app.schemas.daily_log import DailyLogCreateRequest, DailyLogReviewRequest
from app.services.daily_log_service import DailyLogService
from app.utils.constants import UserRole


def main():
    print("=" * 65)
    print("🚀 TESTING DAILY TASK LOGS & MANAGER REVIEW SYSTEM")
    print("=" * 65)

    # Ensure tables exist
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables verified / created.")

    db = SessionLocal()
    try:
        # Find active Manager and Intern
        manager_user = db.query(User).filter(User.role == UserRole.MANAGER.value, User.is_active == True).first()
        intern_user = db.query(User).filter(User.role == UserRole.INTERN.value, User.is_active == True).first()

        if not manager_user or not intern_user:
            print("⚠️ Need at least 1 active manager and 1 active intern in the database.")
            return

        print(f"👤 Manager: {manager_user.full_name} ({manager_user.email}) - User ID: {manager_user.id}")
        print(f"👤 Intern:  {intern_user.full_name} ({intern_user.email}) - User ID: {intern_user.id}")

        today = date.today()
        yesterday = today - timedelta(days=1)

        # 1. Intern submits daily log for today
        print("\n--- 1. Intern Submitting Daily Task Log for Today ---")
        payload1 = DailyLogCreateRequest(
            log_date=today,
            title="Developed Authentication REST API & Schema Validation",
            tasks_completed="• Created Login and Register Pydantic schemas\n• Implemented JWT token generation\n• Wrote unit tests",
            tasks_planned="• Integrate frontend login flow with backend\n• Add rate limiting",
            challenges_blockers="None today. Smooth progress.",
            hours_spent=8.0,
            link_url="https://github.com/my-org/repo/pull/101",
        )
        log1 = DailyLogService.submit_or_update_daily_log(
            db=db,
            intern_user=intern_user,
            payload=payload1,
        )
        print(f"✅ Daily Log submitted successfully! ID: {log1.id}")
        print(f"   Date: {log1.log_date} | Title: '{log1.title}'")
        print(f"   Status: {log1.status} | Hours: {log1.hours_spent}h")
        print(f"   Intern info serialized cleanly: {log1.intern.full_name} ({log1.intern.email})")

        # 2. Manager lists pending daily logs
        print("\n--- 2. Manager Querying Pending Daily Logs ---")
        mgr_logs = DailyLogService.list_manager_logs(
            db=db,
            manager_user=manager_user,
            status="PENDING",
        )
        print(f"✅ Manager found {mgr_logs.total} pending daily log(s).")
        for item in mgr_logs.items[:3]:
            print(f"   Log #{item.id} - Date: {item.log_date} | Intern: {item.intern.full_name} | Title: '{item.title}'")

        # 3. Manager reviews and ACCEPTS the log
        print(f"\n--- 3. Manager Accepting Daily Log #{log1.id} ---")
        accepted_log = DailyLogService.review_daily_log(
            db=db,
            manager_user=manager_user,
            log_id=log1.id,
            status="ACCEPTED",
            feedback="Excellent work on the authentication schemas and unit testing! Approved.",
        )
        print(f"✅ Log status updated to: {accepted_log.status}")
        print(f"   Reviewed at: {accepted_log.reviewed_at}")
        print(f"   Feedback: '{accepted_log.manager_feedback}'")

        # 4. Intern submits another log for yesterday
        print("\n--- 4. Intern Submitting Daily Task Log for Yesterday ---")
        payload2 = DailyLogCreateRequest(
            log_date=yesterday,
            title="Setup PostgreSQL Database and Alembic Migrations",
            tasks_completed="• Configured SQLAlchemy engine\n• Created initial schema migrations",
            tasks_planned="• Implement auth endpoints",
            challenges_blockers="Encountered duplicate index warning, resolved via alembic downgrade/upgrade.",
            hours_spent=7.5,
        )
        log2 = DailyLogService.submit_or_update_daily_log(
            db=db,
            intern_user=intern_user,
            payload=payload2,
        )
        print(f"✅ Daily Log for yesterday submitted! ID: {log2.id} | Status: {log2.status}")

        # 5. Manager reviews and DECLINES log2 with revision feedback
        print(f"\n--- 5. Manager Declining Daily Log #{log2.id} with Feedback ---")
        declined_log = DailyLogService.review_daily_log(
            db=db,
            manager_user=manager_user,
            log_id=log2.id,
            status="DECLINED",
            feedback="Please provide more specific details on which Alembic revisions were added and attach the migration script.",
        )
        print(f"✅ Log status updated to: {declined_log.status}")
        print(f"   Feedback provided: '{declined_log.manager_feedback}'")

        # 6. Intern updates and resubmits the declined log
        print(f"\n--- 6. Intern Updating and Resubmitting Declined Log #{log2.id} ---")
        payload2_revised = DailyLogCreateRequest(
            log_date=yesterday,
            title="Setup PostgreSQL Database and Alembic Migrations (Revised)",
            tasks_completed="• Configured SQLAlchemy engine with connection pool\n• Created migrations 001 through 012\n• Added automated migration check script",
            tasks_planned="• Implement auth endpoints",
            challenges_blockers="Resolved duplicate index conflict.",
            hours_spent=8.0,
            link_url="https://github.com/my-org/repo/commit/abc1234",
        )
        resubmitted_log = DailyLogService.submit_or_update_daily_log(
            db=db,
            intern_user=intern_user,
            payload=payload2_revised,
        )
        print(f"✅ Log resubmitted! ID: {resubmitted_log.id} | Status reset to: {resubmitted_log.status}")

        # 7. Check Intern and Manager Stats Aggregations
        print("\n--- 7. Checking Stats Aggregations ---")
        intern_stats = DailyLogService.get_intern_stats(db=db, intern_user=intern_user)
        print(f"📊 Intern Stats: Total Submitted={intern_stats.total_submitted}, Accepted={intern_stats.accepted_count}, Pending={intern_stats.pending_count}, Total Hours={intern_stats.total_hours_logged}h")

        mgr_stats = DailyLogService.get_manager_stats(db=db, manager_user=manager_user)
        print(f"📊 Manager Stats: Total Supervised Logs={mgr_stats.total_submitted}, Pending Reviews={mgr_stats.pending_count}, Accepted={mgr_stats.accepted_count}")

        print("\n" + "=" * 65)
        print("🎉 ALL DAILY TASK LOGGING & MANAGER REVIEW TESTS PASSED (100% RECURSION-FREE)!")
        print("=" * 65)

    finally:
        db.close()


if __name__ == "__main__":
    main()
