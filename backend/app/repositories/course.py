from sqlalchemy import select

from app.models import Course, Assignment as A
from .common import get


def catalog(db, employee_id, category=None, active=None, search=None, key=None):
    q = select(Course)
    if employee_id is not None:
        q = q.where(Course.id.in_(select(A.corso_id).where(A.dipendente_id == employee_id)))
    if category:
        q = q.where(Course.categoria == category)
    if active is not None:
        q = q.where(Course.attivo == active)
    if search:
        q = q.where(Course.titolo.icontains(search, autoescape=True))
    if key:
        q = q.where(Course.id == key)
    return db.scalars(q.order_by(Course.titolo)).all()


def delete(db, key):
    db.delete(get(db, Course, key, lock=True))
    db.commit()
