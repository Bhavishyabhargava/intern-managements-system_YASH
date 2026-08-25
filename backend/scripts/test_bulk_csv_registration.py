import os
import sys
import uuid

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy.orm import Session
from app.database.session import SessionLocal, engine
from app.database.base import Base
import app.models
from app.models.user import User, Intern, Manager
from app.services.manager_service import ManagerService


def test_bulk_csv_upload():
    print("\n" + "="*70)
    print("🧪 TESTING: Bulk CSV Interns Registration & Error Isolation")
    print("="*70)

    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()

    try:
        manager_user = db.query(User).filter(User.role == "MANAGER").first()
        if not manager_user:
            print("⚠️ No manager found in DB.")
            return

        unique = uuid.uuid4().hex[:4]

        # Prepare a simulated CSV string with valid rows, duplicate email, and bad row
        csv_data = f"""first_name,last_name,email,password,phone,college,major,start_date,end_date
Deepak,Verma,deepak.verma_{unique}@test.com,Welcome@123,+91 9123456780,IIT Kharagpur,Full Stack,2026-08-01,2026-11-30
Priya,Nair,priya.nair_{unique}@test.com,Welcome@123,+91 9123456781,BITS Goa,Cloud & DevOps,2026-08-15,2026-12-15
Duplicate,User,deepak.verma_{unique}@test.com,Welcome@123,+91 9123456782,IIT Bombay,AI,2026-08-01,2026-11-30
Invalid,Record,invalid-email-format,Welcome@123,,General,General,,
""".encode("utf-8")

        print(f"👉 Submitting CSV file for Manager: {manager_user.full_name}")
        result = ManagerService.bulk_register_interns_csv(
            db=db,
            manager_user=manager_user,
            csv_file_bytes=csv_data,
        )

        print(f"\n📊 Bulk Upload Result Summary:")
        print(f"   - Total Rows Processed: {result.total_processed}")
        print(f"   - Successfully Created: {result.successful_count}")
        print(f"   - Failed / Skipped:     {result.failed_count}")

        print("\n✅ Successfully Created Interns:")
        for intern in result.created_interns:
            print(f"   • {intern.user.full_name} ({intern.user.email}) - {intern.college} | {intern.major}")

        if result.errors:
            print("\n⚠️ Isolated Errors & Skipped Rows:")
            for err in result.errors:
                print(f"   • Row #{err.row} ({err.email or 'N/A'}): {err.reason}")

        assert result.successful_count == 2, f"Expected 2 successful, got {result.successful_count}"
        assert result.failed_count == 2, f"Expected 2 failed, got {result.failed_count}"
        print("\n🎉 All assertions passed! Bulk CSV engine is working reliably.")

    finally:
        db.close()


if __name__ == "__main__":
    test_bulk_csv_upload()
