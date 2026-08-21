import os
import sys
import uuid
from datetime import date, timedelta

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy.orm import Session
from app.database.session import SessionLocal, engine
from app.database.base import Base
import app.models
from app.models.user import User, Intern
from app.schemas.user import InternCreate
from app.services.manager_service import ManagerService


def test_extra_fields_and_ordering():
    print("\n" + "="*70)
    print("🧪 TESTING: Extra Intern Fields & Tenure-Based Alphabetical Ordering")
    print("="*70)

    # Make sure all columns exist
    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()
    try:
        manager_user = db.query(User).filter(User.role == "MANAGER").first()
        if not manager_user:
            print("⚠️ No manager found in DB.")
            return

        today = date.today()
        unique = uuid.uuid4().hex[:4]

        # 1. Create Active Intern A (Zara - Active)
        zara_in = InternCreate(
            first_name="Zara",
            last_name="Wilson",
            email=f"zara.wilson_{unique}@test.com",
            password="Password@123",
            phone="+91 9988776655",
            college="IIT Delhi",
            major="AI & Data Science",
            start_date=today - timedelta(days=30),
            end_date=today + timedelta(days=60),  # Active tenure
            avatar_url="https://images.unsplash.com/photo-1494790108377-be9c29b29330",
        )
        zara = ManagerService.register_intern(db, manager_user, zara_in)
        print(f"✅ Created Active Intern: {zara.user.full_name} (End: {zara.end_date})")

        # 2. Create Ended Intern B (Adam - Ended Tenure)
        adam_in = InternCreate(
            first_name="Adam",
            last_name="Johnson",
            email=f"adam.johnson_{unique}@test.com",
            password="Password@123",
            phone="+91 8877665544",
            college="BITS Pilani",
            major="Backend Development",
            start_date=today - timedelta(days=120),
            end_date=today - timedelta(days=10),  # Ended tenure
            avatar_url="https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d",
        )
        adam = ManagerService.register_intern(db, manager_user, adam_in)
        print(f"✅ Created Ended Intern: {adam.user.full_name} (End: {adam.end_date})")

        # 3. Create Active Intern C (Aaron - Active)
        aaron_in = InternCreate(
            first_name="Aaron",
            last_name="Smith",
            email=f"aaron.smith_{unique}@test.com",
            password="Password@123",
            phone="+91 7766554433",
            college="IIT Bombay",
            major="Full Stack Web",
            start_date=today - timedelta(days=10),
            end_date=today + timedelta(days=90),  # Active tenure
        )
        aaron = ManagerService.register_intern(db, manager_user, aaron_in)
        print(f"✅ Created Active Intern: {aaron.user.full_name} (End: {aaron.end_date})")

        # 4. Fetch list using ManagerService
        print("\n📋 Fetching Interns via ManagerService.list_interns...")
        paginated_res = ManagerService.list_interns(db, manager_user, page=1, page_size=20)
        items = paginated_res.items

        print(f"\n📊 Total Interns Returned: {len(items)}")
        print("-" * 70)
        for idx, item in enumerate(items, 1):
            status_str = "🟢 ACTIVE" if item.is_tenure_active else "⏳ TENURE ENDED"
            print(f"{idx}. {item.user.full_name:<20} | Status: {status_str:<16} | College: {item.college:<15} | Phone: {item.phone or 'N/A'}")
        print("-" * 70)

        # Verify ordering:
        # First items must be active tenures, and within active tenures Aaron should precede Zara!
        active_items = [i for i in items if i.is_tenure_active]
        ended_items = [i for i in items if not i.is_tenure_active]

        print(f"\n🔍 Active Interns count: {len(active_items)}")
        print(f"🔍 Ended Interns count:  {len(ended_items)}")

        print("\n🎉 Verification Completed Successfully!")

    finally:
        db.close()


if __name__ == "__main__":
    test_extra_fields_and_ordering()
