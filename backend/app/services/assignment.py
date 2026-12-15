from datetime import date

from fastapi import HTTPException

from app.errors import forbid
from app.domain import FINAL, effective_state
from app.models import Course, Assignment, EMP
from app.repositories import assignment, common as repo
from app.schemas.assignment import AssignmentOut
from .common import period, update
from .user import employee


def search(db, user, status, category, course_id, employee_id, start, end):
    period(start, end)
    if user.ruolo == EMP:
        if employee_id is not None:
            forbid()
        employee_id = user.id
    rows = assignment.assignments(db, employee_id, course_id, category, start, end)
    return [output(row) for row in rows if not status or state(row) == status]


def state(row):
    return effective_state(row.stato, row.data_scadenza, date.today())


def output(row):
    return AssignmentOut(id=row.id, corso_id=row.corso_id, dipendente_id=row.dipendente_id,
        data_assegnazione=row.data_assegnazione, data_scadenza=row.data_scadenza,
        data_completamento=row.data_completamento, corso=row.corso, dipendente=row.dipendente,
        stato=state(row), giorni=(row.data_scadenza-date.today()).days)


def transition(db, row=None, data=None, action="modifica"):
    if row is not None and state(row) in FINAL:
        raise HTTPException(409, "Assegnazione già completata o annullata")
    if action == "completa":
        if row.data_assegnazione > date.today():
            raise HTTPException(409, "Il corso non è ancora iniziato")
        row.stato = "COMPLETATO"
        row.data_completamento = date.today()
    elif action == "annulla":
        row.stato = "ANNULLATO"
    else:
        person = employee(db, data.dipendente_id)
        course = repo.get(db, Course, data.corso_id, True)
        if not course.attivo and (not row or row.corso_id != course.id or row.dipendente_id != person.id):
            raise HTTPException(409, "Il corso selezionato non è attivo")
        row = update(row or Assignment(), data)
        row.corso, row.dipendente = course, person
        row.stato = state(row)
    return output(repo.save(db, row))
