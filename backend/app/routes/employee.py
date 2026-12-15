from fastapi import APIRouter
from pydantic import PositiveInt

from app.dependencies import DB, Manager
from app.schemas.user import Person
from app.services import user as service

router = APIRouter()


@router.get("/dipendenti", response_model=list[Person])
def dipendenti(db: DB, admin: Manager):
    return service.employees(db)


@router.get("/dipendenti/{id}", response_model=Person)
def dipendente(id: PositiveInt, db: DB, admin: Manager):
    return service.employee(db, id)
