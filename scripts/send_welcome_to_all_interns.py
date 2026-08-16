import sys
import os
from datetime import datetime

# Ensure backend path is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database.session import SessionLocal
from app.models.user import Intern, User
from app.services.email_service import EmailService
from app.core.config import settings

def send_to_all():
    print("=" * 70)
    print("📧 YASH Technologies - Bulk Welcome Email Sender for All Interns")
    print("=" * 70)
    print(f"SMTP Host: {settings.SMTP_HOST}:{settings.SMTP_PORT}")
    print(f"Sender Email: {settings.SMTP_USER}")
    print("=" * 70)

    if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        print("\n❌ Error: SMTP_USER and SMTP_PASSWORD are not configured in backend/.env")
        return

    db = SessionLocal()
    try:
        interns = db.query(Intern).all()
        if not interns:
            print("\nNo registered interns found in the database.")
            return

        print(f"\nFound {len(interns)} registered intern(s). Triggering welcome emails...\n")

        success_count = 0
        fail_count = 0

        for idx, intern in enumerate(interns, 1):
            user = intern.user
            if not user or not user.email:
                continue

            manager_name = intern.manager.user.full_name if (intern.manager and intern.manager.user) else "Arun lal sir"
            technology = intern.major if intern.major else "Software Engineering"
            created_date = intern.created_at.strftime("%B %d, %Y") if intern.created_at else datetime.now().strftime("%B %d, %Y")

            print(f"[{idx}/{len(interns)}] Sending welcome email to {user.full_name} ({user.email})...")

            sent = EmailService.send_welcome_intern_email(
                to_email=user.email,
                full_name=user.full_name,
                raw_password="[Your Registered Password]",
                manager_name=manager_name,
                technology=technology,
                start_date=created_date,
            )

            if sent:
                print(f"    ✅ Delivered to {user.email}")
                success_count += 1
            else:
                print(f"    ❌ Failed to send to {user.email}")
                fail_count += 1

        print("\n" + "=" * 70)
        print(f"📊 BULK EMAIL DISPATCH SUMMARY:")
        print(f"   Successfully Sent: {success_count}")
        print(f"   Failed: {fail_count}")
        print("=" * 70)

    finally:
        db.close()

if __name__ == "__main__":
    send_to_all()
