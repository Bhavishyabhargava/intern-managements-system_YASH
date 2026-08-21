import os
import sys

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database.base import Base
from app.database.session import engine
import app.models  # Loads all models including ProjectSubmission


def init_table():
    print("Creating project_submissions table in database...")
    Base.metadata.create_all(bind=engine)
    print("✅ project_submissions table ready!")


if __name__ == "__main__":
    init_table()
