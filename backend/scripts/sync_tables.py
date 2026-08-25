import os
import sys

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database.base import Base
from app.database.session import engine
import app.models

def test_db_sync():
    print("Checking and creating all tables in PostgreSQL...")
    Base.metadata.create_all(bind=engine)
    print("✅ All tables verified in PostgreSQL!")

if __name__ == "__main__":
    test_db_sync()
