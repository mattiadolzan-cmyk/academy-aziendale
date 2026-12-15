from datetime import date
from sqlalchemy import func, select

from app.models import Assignment as A, Course


def report(db, employee, category, month, start, end):
    period = func.date_trunc("month", A.data_assegnazione)
    total = func.count(A.id)
    done = total.filter(A.stato == "COMPLETATO")
    q = select(period, Course.categoria, total, done).select_from(A).join(A.corso).where(A.stato != "ANNULLATO")
    if employee:
        q = q.where(A.dipendente_id == employee)
    if category:
        q = q.where(Course.categoria == category)
    if month:
        q = q.where(period == date.fromisoformat(month+"-01"))
    if start:
        q = q.where(A.data_assegnazione >= start)
    if end:
        q = q.where(A.data_assegnazione <= end)
    return db.execute(q.group_by(period, Course.categoria).order_by(period.desc(), Course.categoria)).all()
