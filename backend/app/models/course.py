from sqlalchemy import Boolean, CheckConstraint, Column, Integer, Numeric, String, Text

from .base import Base


class Course(Base):
    __tablename__ = "corsi_academy"
    id = Column(Integer, primary_key=True)
    titolo = Column(String(255), nullable=False)
    descrizione = Column(Text)
    categoria = Column(String(100), nullable=False, index=True)
    durata_ore = Column(Numeric(6,2), nullable=False)
    obbligatorio = Column(Boolean, nullable=False, server_default="false")
    attivo = Column(Boolean, nullable=False, server_default="true")
    __table_args__ = (CheckConstraint("durata_ore>0"),)
