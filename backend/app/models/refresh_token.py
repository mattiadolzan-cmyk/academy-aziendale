from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from .base import Base


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"
    id = Column(Integer, primary_key=True)
    utente_id = Column(ForeignKey("utenti.id", ondelete="RESTRICT"), nullable=False, index=True)
    utente = relationship("User", back_populates="refresh_tokens")
    jti = Column(String(32), nullable=False, unique=True)
    created_at = Column(DateTime(timezone=True), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False, index=True)
    revoked_at = Column(DateTime(timezone=True))
    replaced_by = Column(ForeignKey("refresh_tokens.id"), unique=True)
