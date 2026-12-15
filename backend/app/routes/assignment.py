from datetime import date

from fastapi import APIRouter
from pydantic import PositiveInt

from app.dependencies import DB, Current, Employee, Manager, Owned
from app.schemas.assignment import AssignmentCreate, AssignmentEdit, AssignmentOut, State
from app.services import assignment as service

router = APIRouter()


@router.get("/assegnazioni-corsi", response_model=list[AssignmentOut])
def assegnazioni(db: DB, user: Current, stato: State | None = None, categoria: str | None = None,
                 corsoId: PositiveInt | None = None, dipendenteId: PositiveInt | None = None,
                 scadenzaDa: date | None = None, scadenzaA: date | None = None):
    return service.search(db, user, stato, categoria, corsoId, dipendenteId, scadenzaDa, scadenzaA)


@router.get("/assegnazioni-corsi/{id}", response_model=AssignmentOut)
def dettaglio(row: Owned):
    return service.output(row)


@router.post("/assegnazioni-corsi", status_code=201, response_model=AssignmentOut)
def assegna(data: AssignmentCreate, db: DB, admin: Manager):
    return service.transition(db, data=data)


@router.put("/assegnazioni-corsi/{id}", response_model=AssignmentOut)
def modifica(data: AssignmentEdit, db: DB, admin: Manager, row: Owned):
    return service.transition(db, row, data)


@router.put("/assegnazioni-corsi/{id}/annulla", response_model=AssignmentOut)
def annulla(db: DB, admin: Manager, row: Owned):
    return service.transition(db, row, action="annulla")


@router.put("/assegnazioni-corsi/{id}/completa", response_model=AssignmentOut)
def completa(db: DB, user: Employee, row: Owned):
    return service.transition(db, row, action="completa")
