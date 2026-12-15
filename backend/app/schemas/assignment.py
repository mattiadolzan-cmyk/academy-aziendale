from datetime import date
from typing import Literal
from pydantic import PositiveInt, model_validator

from .common import Schema
from .course import CourseOut
from .user import Person


State = Literal["ASSEGNATO","COMPLETATO","SCADUTO","ANNULLATO"]


class AssignmentCreate(Schema):
    corso_id: PositiveInt
    dipendente_id: PositiveInt
    data_assegnazione: date
    data_scadenza: date

    @model_validator(mode="after")
    def dates(self):
        if self.data_scadenza < self.data_assegnazione:
            raise ValueError("La scadenza precede l’assegnazione")
        return self


class AssignmentEdit(AssignmentCreate):
    pass


class AssignmentOut(AssignmentCreate):
    id: int
    stato: State
    data_completamento: date | None
    corso: CourseOut
    dipendente: Person
    giorni: int
