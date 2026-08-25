"""
Data repositories (CRUD operations) package.
"""

from app.repositories.user import InternRepository, ManagerRepository, UserRepository

__all__ = ["UserRepository", "ManagerRepository", "InternRepository"]
