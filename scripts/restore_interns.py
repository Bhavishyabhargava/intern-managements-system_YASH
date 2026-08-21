import os
import sys

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy.orm import Session
from app.database.session import SessionLocal, engine
from app.database.base import Base
import app.models
from app.models.user import User, Intern, Manager

def restore_all_intern_profiles():
    print("Checking and restoring all intern profiles...")
    db: Session = SessionLocal()
    try:
        # 1. Fetch manager
        manager = db.query(Manager).first()
        manager_id = manager.id if manager else None

        # 2. Find all users with role 'INTERN'
        intern_users = db.query(User).filter(User.role == "INTERN").all()
        print(f"Found {len(intern_users)} User accounts with role INTERN:")

        restored_count = 0
        for u in intern_users:
            intern_profile = db.query(Intern).filter(Intern.user_id == u.id).first()
            if not intern_profile:
                print(f" -> Creating missing Intern profile for: {u.full_name} ({u.email})")
                intern_profile = Intern(
                    user_id=u.id,
                    manager_id=manager_id,
                    college="General",
                    major="Computer Science",
                )
                db.add(intern_profile)
                restored_count += 1
            else:
                # If manager_id is None, link to active manager so they are visible
                if intern_profile.manager_id is None and manager_id:
                    intern_profile.manager_id = manager_id
                print(f" -> Existing Intern: {u.full_name} (ID: {intern_profile.id}, Manager: {intern_profile.manager_id})")

        db.commit()
        print(f"✅ Sync complete! Restored {restored_count} profiles. All interns are intact.")
    finally:
        db.close()

if __name__ == "__main__":
    restore_all_intern_profiles()
