from fastapi import HTTPException

from app.models import Course, EMP
from app.repositories import course as courses, common as repo
from .common import update


def catalog(db, user, category=None, active=None, search=None, key=None):
    employee_id = user.id if user.ruolo == EMP else None
    return courses.catalog(db, employee_id, category, active, search, key)


def detail(db, user, key):
    rows = catalog(db, user, key=key)
    if not rows:
        raise HTTPException(404, "Corso non trovato")
    return rows[0]


def create(db, data):
    return repo.save(db, Course(**data.model_dump()))


def edit(db, key, data):
    row = repo.get(db, Course, key, lock=True)
    return repo.save(db, update(row, data))


def deactivate(db, key):
    row = repo.get(db, Course, key, lock=True)
    row.attivo = False
    return repo.save(db, row)


def delete(db, key):
    courses.delete(db, key)
