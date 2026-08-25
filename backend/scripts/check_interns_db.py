import os
import sys

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy.orm import Session
from app.database.session import SessionLocal
from app.models.user import User, Intern, Manager

def check_all_interns():
    db: Session = SessionLocal()
    try:
        users = db.query(User).filter(User.role == "INTERN").all()
        interns = db.query(Intern).all()
        managers = db.query(Manager).all()
        
        print(f"Total Users with role INTERN: {len(users)}")
        for u in users:
            print(f" - User ID {u.id}: {u.full_name} ({u.email}) [Active: {u.is_active}]")
            
        print(f"\nTotal Intern records: {len(interns)}")
        for i in interns:
            u_name = i.user.full_name if i.user else "NO_USER"
            print(f" - Intern ID {i.id}: {u_name}, Manager ID: {i.manager_id}, College: {i.college}, Major: {i.major}, End Date: {i.end_date}")
            
        print(f"\nTotal Managers: {len(managers)}")
        for m in managers:
            m_name = m.user.full_name if m.user else "NO_USER"
            print(f" - Manager ID {m.id} (User ID {m.user_id}): {m_name}")
            
    finally:
        db.close()

if __name__ == "__main__":
    check_all_interns()
