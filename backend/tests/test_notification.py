from app.core.security import create_access_token, hash_password
from app.models.user import User
from app.services.notification_service import NotificationService


def test_create_notification(db_session):
    """Service successfully creates persistent notification."""
    user = User(email="notif_user@test.com", password_hash=hash_password("123"), full_name="Notif User", role="INTERN", is_active=True)
    db_session.add(user)
    db_session.commit()

    notification = NotificationService.create_notification(
        db=db_session,
        user_id=user.id,
        title="Task Assigned",
        message="You have been assigned to Task Alpha",
        notification_type="INFO",
    )
    assert notification is not None
    assert notification.title == "Task Assigned"
    assert notification.is_read is False


def test_list_user_notifications(client, db_session):
    """User can list their own notifications."""
    user = User(email="list_notif@test.com", password_hash=hash_password("123"), full_name="User", role="INTERN", is_active=True)
    db_session.add(user)
    db_session.commit()

    NotificationService.create_notification(db=db_session, user_id=user.id, title="N1", message="M1")

    token = create_access_token(subject=user.id, extra_claims={"role": "INTERN"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/notifications", headers=headers)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["success"] is True
    assert json_data["data"]["total"] == 1
    assert json_data["data"]["items"][0]["title"] == "N1"


def test_mark_notification_read(client, db_session):
    """User can mark their own notification as read."""
    user = User(email="read_notif@test.com", password_hash=hash_password("123"), full_name="User", role="INTERN", is_active=True)
    db_session.add(user)
    db_session.commit()

    n = NotificationService.create_notification(db=db_session, user_id=user.id, title="Unread", message="Msg")

    token = create_access_token(subject=user.id, extra_claims={"role": "INTERN"})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.patch(f"/api/v1/notifications/{n.id}/read", headers=headers)
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["data"]["is_read"] is True


def test_notification_ownership_protection(client, db_session):
    """User attempting to mark another user's notification receives HTTP 404 Not Found."""
    u1 = User(email="nu1@test.com", password_hash=hash_password("123"), full_name="U1", role="INTERN", is_active=True)
    u2 = User(email="nu2@test.com", password_hash=hash_password("123"), full_name="U2", role="INTERN", is_active=True)
    db_session.add_all([u1, u2])
    db_session.commit()

    n2 = NotificationService.create_notification(db=db_session, user_id=u2.id, title="U2 Notif", message="Msg")

    t1 = create_access_token(subject=u1.id, extra_claims={"role": "INTERN"})
    h1 = {"Authorization": f"Bearer {t1}"}

    response = client.patch(f"/api/v1/notifications/{n2.id}/read", headers=h1)
    assert response.status_code == 404
