"""Importare il pacchetto registra tutte le tabelle nei metadati di Alembic."""
from .base import Base
from .user import User, ADMIN, EMP
from .refresh_token import RefreshToken
from .course import Course
from .assignment import Assignment

__all__ = ["Base", "User", "ADMIN", "EMP", "RefreshToken", "Course", "Assignment"]
