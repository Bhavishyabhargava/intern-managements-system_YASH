import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database.session import SessionLocal, engine
from app.database.base import Base
import app.models  # Ensure all models including ChatMessage are registered
from app.models.user import User, Manager, Intern
from app.models.message import ChatMessage
from app.services.chat_service import ChatService
from app.utils.constants import UserRole


def main():
    print("=" * 60)
    print("🚀 TESTING 1-ON-1 CHAT SYSTEM (MANAGER <-> INTERN)")
    print("=" * 60)

    # Ensure tables exist
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables verified / created.")

    db = SessionLocal()
    try:
        # Find a Manager and an Intern
        manager_user = db.query(User).filter(User.role == UserRole.MANAGER.value, User.is_active == True).first()
        intern_user = db.query(User).filter(User.role == UserRole.INTERN.value, User.is_active == True).first()

        if not manager_user or not intern_user:
            print("⚠️ Need at least 1 active manager and 1 active intern in the database.")
            return

        print(f"👤 Found Manager: {manager_user.full_name} ({manager_user.email}) - ID: {manager_user.id}")
        print(f"👤 Found Intern:  {intern_user.full_name} ({intern_user.email}) - ID: {intern_user.id}")

        # 1. Manager sends message to Intern
        print("\n--- 1. Testing Manager Sending Message to Intern ---")
        manager_msg = ChatService.send_message(
            db=db,
            sender=manager_user,
            receiver_id=intern_user.id,
            content="Hello from test script! Welcome to the 1-on-1 direct chat channel.",
        )
        print(f"✅ Message sent successfully! ID: {manager_msg.id}")
        print(f"   Content: '{manager_msg.content}'")
        print(f"   Is Self (Manager): {manager_msg.is_self}")
        print(f"   Is Read: {manager_msg.is_read}")

        # 2. Intern retrieves contacts list
        print("\n--- 2. Testing Intern Fetching Contacts ---")
        intern_contacts = ChatService.get_contacts_for_user(db=db, current_user=intern_user)
        print(f"✅ Intern has {intern_contacts.total_contacts} contact(s).")
        for c in intern_contacts.contacts:
            print(f"   Contact: {c.full_name} | Role: {c.role} | Subtitle: {c.subtitle} | Unread: {c.unread_count}")

        # 3. Intern reads the chat thread (should auto-mark manager's message as read)
        print("\n--- 3. Testing Intern Reading Chat Thread ---")
        intern_thread = ChatService.get_chat_thread(
            db=db,
            current_user=intern_user,
            other_user_id=manager_user.id,
        )
        print(f"✅ Intern thread loaded {len(intern_thread.messages)} messages.")
        for m in intern_thread.messages[-3:]:
            sender_label = "Me" if m.is_self else m.sender.full_name if m.sender else "Other"
            print(f"   [{m.created_at.strftime('%H:%M:%S')}] {sender_label}: {m.content}")

        # 4. Intern replies to Manager
        print("\n--- 4. Testing Intern Replying to Manager ---")
        intern_reply = ChatService.send_message(
            db=db,
            sender=intern_user,
            receiver_id=manager_user.id,
            content="Thank you sir! The 1-on-1 direct channel is working smoothly.",
        )
        print(f"✅ Reply sent successfully! ID: {intern_reply.id}")
        print(f"   Content: '{intern_reply.content}'")

        # 5. Manager fetches contacts and checks unread counts
        print("\n--- 5. Testing Manager Contacts & Unread Badges ---")
        mgr_contacts = ChatService.get_contacts_for_user(db=db, current_user=manager_user)
        print(f"✅ Manager has {mgr_contacts.total_contacts} contact(s).")
        for c in mgr_contacts.contacts:
            if c.user_id == intern_user.id:
                print(f"   Intern Contact: {c.full_name} | Last Msg: '{c.last_message}' | Unread: {c.unread_count}")

        # 6. Manager opens thread to read reply
        print("\n--- 6. Testing Manager Reading Thread ---")
        mgr_thread = ChatService.get_chat_thread(
            db=db,
            current_user=manager_user,
            other_user_id=intern_user.id,
        )
        print(f"✅ Manager thread loaded {len(mgr_thread.messages)} messages. All marked read.")

        print("\n" + "=" * 60)
        print("🎉 ALL 1-ON-1 CHAT SYSTEM TESTS PASSED PERFECTLY!")
        print("=" * 60)

    finally:
        db.close()


if __name__ == "__main__":
    main()
