import os
import sys
import uuid

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy.orm import Session
from app.database.session import SessionLocal
from app.models.user import User
from app.schemas.user import InternCreate
from app.services.manager_service import ManagerService


def test_register_intern():
    print("\n" + "="*60)
    print("🧪 TESTING: Register Intern Service Endpoint")
    print("="*60)

    db: Session = SessionLocal()
    try:
        manager_user = db.query(User).filter(User.role == "MANAGER").first()
        if not manager_user:
            print("⚠️ No manager user found in database.")
            return

        unique_id = uuid.uuid4().hex[:6]
        intern_in = InternCreate(
            email=f"alex.miller_{unique_id}@test.com",
            full_name="Alex Miller",
            password="Password@123",
            college="IIT BHU",
            major="Computer Science",
        )

        print(f"👉 Registering Intern under Manager: {manager_user.full_name}")
        intern = ManagerService.register_intern(
            db=db,
            manager_user=manager_user,
            intern_in=intern_in,
        )

        print(f"✅ Intern Registered Successfully!")
        print(f"   - Intern ID: {intern.id}")
        print(f"   - Name:      {intern.user.full_name}")
        print(f"   - Email:     {intern.user.email}")
        print(f"   - College:   {intern.college}")
        print(f"   - Major:     {intern.major}")
    finally:
        db.close()


if __name__ == "__main__":
    test_register_intern()
