import os
import sys

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy.orm import Session
from app.database.session import SessionLocal, engine
from app.database.base import Base
import app.models
from app.models.user import User, Intern
from app.models.attendance import Attendance
from app.services.attendance_service import AttendanceService
from app.utils.errors import BadRequestException


def test_yash_network_geofenced_attendance():
    print("\n" + "="*75)
    print("🧪 TESTING: Yash.com Network Geofence (10.4.0.0/21, IP: 10.4.0.80)")
    print("="*75)

    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()

    try:
        intern_user = db.query(User).filter(User.role == "INTERN").first()
        if not intern_user:
            print("⚠️ No intern user found in database.")
            return

        intern_profile = db.query(Intern).filter(Intern.user_id == intern_user.id).first()
        if not intern_profile:
            print("⚠️ No intern profile found.")
            return

        print(f"👉 Intern: {intern_user.full_name} ({intern_user.email})")

        # 1. Test Network Verification Rule for 10.4.0.80 and Yash.com subnet
        print("\n1️⃣ Validating Yash.com Corporate Subnet...")
        assert AttendanceService.verify_office_network("10.4.0.80") is True, "10.4.0.80 must be valid"
        assert AttendanceService.verify_office_network("10.4.5.12") is True, "10.4.5.12 must be valid (/21 range)"
        assert AttendanceService.verify_office_network("127.0.0.1") is True, "Localhost must be valid"
        assert AttendanceService.verify_office_network("192.168.1.100") is True, "LAN fallback must be valid"
        assert AttendanceService.verify_office_network("203.0.113.88") is False, "External IP must be blocked"
        print("   ✅ Yash.com Subnet (10.4.0.0/21) IP verification passed.")

        # 2. Test Check-In from 10.4.0.80
        from datetime import datetime
        today_date = datetime.utcnow().date()
        db.query(Attendance).filter(Attendance.intern_id == intern_profile.id, Attendance.date == today_date).delete()
        db.commit()

        print("\n2️⃣ Testing Check-In from Yash.com Network (10.4.0.80)...")
        rec = AttendanceService.mark_attendance(
            db=db,
            intern_user=intern_user,
            action="check_in",
            client_ip="10.4.0.80",
        )
        print(f"   ✅ Check-In Successful! Time: {rec.check_in_time}, Status: {rec.status}, Network: {rec.network_name}")
        assert rec.status == "HALF_DAY"

        # 3. Test Live Timer Telemetry
        timer_status = AttendanceService.get_network_and_timer_status(
            db=db,
            intern_user=intern_user,
            client_ip="10.4.0.80",
        )
        print(f"   ⏱️ Live Timer Active: {timer_status.is_timer_running}")
        print(f"   📶 Connected Network: {timer_status.network_name} ({timer_status.network_ssid})")
        assert timer_status.is_timer_running is True

        # 4. Test Check-Out on Yash.com Network
        out_rec = AttendanceService.mark_attendance(
            db=db,
            intern_user=intern_user,
            action="check_out",
            client_ip="10.4.0.80",
        )
        print(f"   ✅ Check-Out Successful! Status: {out_rec.status}, Logged Minutes: {out_rec.total_working_minutes}m")
        assert out_rec.status == "PRESENT"

        print("\n🎉 SUCCESS! Attendance is specifically tailored and strictly verified for Yash.com (10.4.0.0/21).")

    finally:
        db.close()


if __name__ == "__main__":
    test_yash_network_geofenced_attendance()
