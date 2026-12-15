from sqlalchemy import CheckConstraint, Column, Date, Enum, ForeignKey, Integer
from sqlalchemy.orm import relationship

from .base import Base
from .course import Course
from .user import User


states = ("ASSEGNATO", "COMPLETATO", "SCADUTO", "ANNULLATO")


class Assignment(Base):
    __tablename__ = "assegnazioni_corsi"
    id = Column(Integer, primary_key=True)
    corso_id = Column(ForeignKey("corsi_academy.id", ondelete="RESTRICT"), nullable=False, index=True)
    dipendente_id = Column(ForeignKey("utenti.id", ondelete="RESTRICT"), nullable=False, index=True)
    data_assegnazione = Column(Date, nullable=False, index=True)
    data_scadenza = Column(Date, nullable=False, index=True)
    stato = Column(Enum(*states, name="stato"), nullable=False, index=True)
    data_completamento = Column(Date)
    corso = relationship(Course)
    dipendente = relationship(User)
    __table_args__ = (
        CheckConstraint("data_scadenza >= data_assegnazione"),
        CheckConstraint("data_completamento >= data_assegnazione"),
        CheckConstraint("(stato='COMPLETATO') = (data_completamento IS NOT NULL)"),
    )
