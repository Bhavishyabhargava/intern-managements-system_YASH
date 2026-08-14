from app.models.user import Admin, User
from app.scripts.create_initial_admin import create_initial_admin if hasattr(User, "admin_profile") else None
from app.utils.constants import UserRole


def test_admin_model_relationship(db_session):
    """Test Admin ORM model creation and 1:1 cascade relationship with User."""
    from app.core.security import hash_password

    # Create User with ADMIN role
    user = User(
        email="admin_model_test@test.com",
        password_hash=hash_password("SecurePass123!"),
        full_name="Admin Model Test",
        role=UserRole.ADMIN.value,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    # Create linked Admin profile
    admin_profile = Admin(
        user_id=user.id,
        admin_notes="Test admin notes",
    )
    db_session.add(admin_profile)
    db_session.commit()
    db_session.refresh(admin_profile)

    assert admin_profile.id is not None
    assert admin_profile.user_id == user.id
    assert user.admin_profile is not None
    assert user.admin_profile.id == admin_profile.id
    assert user.admin_profile.admin_notes == "Test admin notes"


def test_create_initial_admin_script_execution(db_session):
    """Test create_initial_admin function creates active admin user and linked profile."""
    from scripts.create_initial_admin import create_initial_admin

    result = create_initial_admin(
        email="script_admin@test.com",
        password="SecurePass123!",
        name="Script Admin",
        notes="Created in test",
        db=db_session,
    )
    assert result is True

    # Verify user in database
    db_user = db_session.query(User).filter(User.email == "script_admin@test.com").first()
    assert db_user is not None
    assert db_user.role == "ADMIN"
    assert db_user.is_active is True
    assert db_user.admin_profile is not None
    assert db_user.admin_profile.admin_notes == "Created in test"
