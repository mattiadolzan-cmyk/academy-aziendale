from sqlalchemy import CheckConstraint, Column, Enum, Integer, String
from sqlalchemy.orm import relationship

from .base import Base


EMP = "DIPENDENTE"
ADMIN = "REFERENTE_ACADEMY"


class User(Base):
    __tablename__ = "utenti"
    id = Column(Integer, primary_key=True)
    nome = Column(String(100), nullable=False)
    cognome = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    ruolo = Column(Enum(EMP, ADMIN, name="ruolo"), nullable=False)
    __table_args__ = (CheckConstraint("email=lower(trim(email))"),)

    refresh_tokens = relationship("RefreshToken", back_populates="utente")
