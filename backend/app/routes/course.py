from fastapi import APIRouter
from pydantic import PositiveInt

from app.dependencies import DB, Current, Manager
from app.schemas.course import CourseOut, CourseCreate, CourseEdit
from app.services import course as service

router = APIRouter()


@router.get("/corsi", response_model=list[CourseOut])
def corsi(db: DB, user: Current, categoria: str | None = None,
          attivo: bool | None = None, ricerca: str | None = None):
    return service.catalog(db, user, categoria, attivo, ricerca)


@router.get("/corsi/{id}", response_model=CourseOut)
def corso(id: PositiveInt, db: DB, user: Current):
    return service.detail(db, user, id)


@router.post("/corsi", response_model=CourseOut, status_code=201)
def crea_corso(data: CourseCreate, db: DB, admin: Manager):
    return service.create(db, data)


@router.put("/corsi/{id}", response_model=CourseOut)
def modifica_corso(id: PositiveInt, data: CourseEdit, db: DB, admin: Manager):
    return service.edit(db, id, data)


@router.put("/corsi/{id}/disattiva", response_model=CourseOut)
def disattiva(id: PositiveInt, db: DB, admin: Manager):
    return service.deactivate(db, id)


@router.delete("/corsi/{id}", status_code=204)
def elimina(id: PositiveInt, db: DB, admin: Manager):
    service.delete(db, id)
