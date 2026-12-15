from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models import Assignment as A, Course


def assignments(db, employee, course, category, start, end):
    q = select(A).options(selectinload(A.corso),selectinload(A.dipendente))
    if employee:
        q = q.where(A.dipendente_id == employee)
    if course:
        q = q.where(A.corso_id == course)
    if category:
        q = q.join(A.corso).where(Course.categoria == category)
    if start:
        q = q.where(A.data_scadenza >= start)
    if end:
        q = q.where(A.data_scadenza <= end)
    return db.scalars(q.order_by(A.data_assegnazione.desc(), A.id.desc())).all()
