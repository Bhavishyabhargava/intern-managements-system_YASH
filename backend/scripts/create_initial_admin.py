import argparse
import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parents[1]
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from sqlalchemy.orm import Session
from app.core.security import hash_password
from app.database.session import SessionLocal
from app.models.user import Admin, User
from app.services.auth_service import AuthService
from app.utils.constants import UserRole


def create_initial_admin(email: str, password: str, name: str, notes: str = None, db: Session = None) -> bool:
    """
    Programmatic and CLI helper to bootstrap initial system Administrator account.
    """
    close_session = False
    if db is None:
        db = SessionLocal()
        close_session = True

    try:
        # Check if email already exists in database
        existing_user = db.query(User).filter(User.email.ilike(email.strip())).first()

        if existing_user:
            if existing_user.role == UserRole.ADMIN.value:
                # Ensure Admin profile exists
                admin_profile = db.query(Admin).filter(Admin.user_id == existing_user.id).first()
                if not admin_profile:
                    new_admin_profile = Admin(user_id=existing_user.id, admin_notes=notes or "Initial admin account")
                    db.add(new_admin_profile)
                    db.commit()
                    print(f"[INFO] Created missing Admin profile for existing admin user '{email}'.")
                else:
                    print(f"[WARNING] Admin user '{email}' already exists in database.")
                return True
            else:
                print(f"[ERROR] User with email '{email}' already exists with role '{existing_user.role}'. Cannot promote.")
                return False

        # Validate password strength
        AuthService.validate_password_strength(password)

        # Create new User record with ADMIN role and active status
        admin_user = User(
            email=email.strip().lower(),
            password_hash=hash_password(password),
            full_name=name.strip(),
            role=UserRole.ADMIN.value,
            is_active=True,
        )
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)

        # Create linked Admin profile record
        admin_profile = Admin(
            user_id=admin_user.id,
            admin_notes=notes or "Initial System Administrator created via CLI script",
        )
        db.add(admin_profile)
        db.commit()

        print("=" * 60)
        print(" SUCCESS: Initial Administrator account created successfully!")
        print(f" User ID:    {admin_user.id}")
        print(f" Full Name:  {admin_user.full_name}")
        print(f" Email:      {admin_user.email}")
        print(f" Role:       {admin_user.role}")
        print(f" Active:     {admin_user.is_active}")
        print("=" * 60)
        return True

    except Exception as e:
        db.rollback()
        print(f"[ERROR] Failed to create initial admin: {str(e)}")
        return False
    finally:
        if close_session:
            db.close()


def main():
    parser = argparse.ArgumentParser(
        description="Bootstrap initial System Administrator account for Intern Management System."
    )
    parser.add_argument("--email", required=True, help="Administrator email address (e.g. admin@example.com)")
    parser.add_argument("--password", required=True, help="Administrator password (min 8 chars, upper, lower, num, spec)")
    parser.add_argument("--name", required=True, help="Administrator full name (e.g. 'System Admin')")
    parser.add_argument("--notes", required=False, default=None, help="Optional administrative notes")

    args = parser.parse_args()

    success = create_initial_admin(
        email=args.email,
        password=args.password,
        name=args.name,
        notes=args.notes,
    )
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
