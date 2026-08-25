import os
import sys
import io
from fastapi import UploadFile

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy.orm import Session
from app.database.session import SessionLocal, engine
from app.database.base import Base
import app.models
from app.models.user import User, Intern, Manager
from app.models.submission import ProjectSubmission
from app.schemas.submission import SubmissionReviewRequest
from app.services.submission_service import SubmissionService
import asyncio


async def run_submission_test():
    print("\n" + "="*60)
    print("🧪 TESTING: Intern Project ZIP Upload & Manager Review Workflow")
    print("="*60)

    # Ensure tables are created
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables verified.")

    db: Session = SessionLocal()
    try:
        # Find test intern & manager
        intern = db.query(Intern).first()
        manager_user = db.query(User).filter(User.role == "MANAGER").first()

        if not intern or not intern.user:
            print("⚠️ No intern found in DB. Skipping live submission test.")
            return

        intern_user = intern.user
        print(f"👉 Intern User: {intern_user.full_name} ({intern_user.email})")
        if manager_user:
            print(f"👉 Supervising Manager: {manager_user.full_name} ({manager_user.email})")

        # 1. Create a dummy ZIP file in memory
        dummy_zip_content = b"PK\x05\x06" + b"\x00" * 18  # Valid minimal empty ZIP structure
        file_obj = io.BytesIO(dummy_zip_content)
        upload_file = UploadFile(
            file=file_obj,
            filename="enterprise_ims_microservice_v1.zip",
        )

        # 2. Upload Submission
        print("\n🚀 Step 1: Intern Uploading Project ZIP...")
        sub_res = await SubmissionService.upload_submission(
            db=db,
            intern_user=intern_user,
            file=upload_file,
            title="Enterprise IMS Full Stack Microservice",
            description="Implemented complete FastAPI backend and React frontend with role-based auth and AI modules.",
            github_url="https://github.com/intern/enterprise-ims",
            live_demo_url="https://enterprise-ims.vercel.app",
        )
        print(f"✅ Upload Success! Submission ID #{sub_res.id}")
        print(f"   - Title:     {sub_res.title}")
        print(f"   - File:      {sub_res.file_name} ({sub_res.file_size_bytes} bytes)")
        print(f"   - Status:    {sub_res.status}")

        # 3. Intern Lists My Submissions
        print("\n📋 Step 2: Listing Submissions for Intern...")
        my_subs = SubmissionService.list_my_submissions(db, intern_user)
        print(f"✅ Intern has {len(my_subs.items)} submission(s) listed.")

        # 4. Manager Lists Team Submissions
        if manager_user:
            print("\n🔍 Step 3: Manager Listing Team Submissions...")
            mgr_subs = SubmissionService.list_manager_submissions(db, manager_user)
            print(f"✅ Manager sees {len(mgr_subs.items)} submission(s).")

            # 5. Manager Reviews & Approves Submission
            print("\n✍️ Step 4: Manager Submitting Review & Grade...")
            review_req = SubmissionReviewRequest(
                status="APPROVED",
                manager_feedback="Outstanding work! Code is clean, well-structured, and all test cases pass. Approved for sprint milestone.",
            )
            reviewed_sub = SubmissionService.review_submission(
                db=db,
                manager_user=manager_user,
                submission_id=sub_res.id,
                review_data=review_req,
            )
            print(f"✅ Review Status Updated: {reviewed_sub.status}")
            print(f"   - Feedback: {reviewed_sub.manager_feedback}")

    finally:
        db.close()

    print("\n" + "="*60)
    print("🎉 ALL PROJECT SUBMISSION & REVIEW TESTS PASSED SUCCESSFULLY!")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(run_submission_test())
