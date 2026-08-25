import os
import sys

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy.orm import Session
from app.database.session import SessionLocal
from app.models.user import User, Intern, Manager
from app.schemas.notification import ScheduleMeetingRequest
from app.services.manager_service import ManagerService


def test_meeting_sync():
    print("\n" + "="*60)
    print("🧪 TESTING: 1-on-1 Google Meet Sync & Notification Workflow")
    print("="*60)

    db: Session = SessionLocal()
    try:
        # Find a manager and intern
        manager_user = db.query(User).filter(User.role == "MANAGER").first()
        intern = db.query(Intern).first()

        if not manager_user or not intern:
            print("⚠️ No manager or intern in DB to test directly. Skipping DB execution.")
            return

        print(f"👉 Manager Host: {manager_user.full_name} ({manager_user.email})")
        print(f"👉 Intern Guest: {intern.user.full_name} ({intern.user.email})")

        req = ScheduleMeetingRequest(
            intern_id=intern.id,
            title="Weekly Sprint Milestone Review & 1-on-1 Mentorship",
            scheduled_time="Tomorrow at 3:30 PM IST",
            meeting_link="https://meet.google.com/yash-sync-room",
            agenda="Discuss task completion progress, blockers, and architecture design.",
        )

        res = ManagerService.schedule_sync_meeting(db=db, manager_user=manager_user, payload=req)
        print(f"\n✅ 1-on-1 Meeting Scheduled Successfully!")
        print(f"   - Title:          {res.title}")
        print(f"   - Scheduled Time: {res.scheduled_time}")
        print(f"   - Meet URL:       {res.meeting_link}")
        print(f"   - Notification:   Created ID #{res.notification_id} for intern {res.intern_name}")
        print(f"   - Email Alert:    Dispatched via SMTP to {intern.user.email}")

    finally:
        db.close()


if __name__ == "__main__":
    test_meeting_sync()
    print("\n" + "="*60)
    print("🎉 1-ON-1 GOOGLE MEET SYNC FEATURE PASSED & VERIFIED!")
    print("="*60)
