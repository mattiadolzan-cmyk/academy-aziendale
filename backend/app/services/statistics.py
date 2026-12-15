from fastapi import HTTPException

from app.domain import completion_rate
from app.repositories.statistics import report
from app.schemas.statistics import Summary
from .common import period


def statistics(db, employee_id, category, month, start, end):
    period(start, end)
    if month and month.startswith("0000"):
        raise HTTPException(422, "Anno non valido")
    return [Summary(mese=m.strftime("%Y-%m"), categoria=c, numeroAssegnazioni=n,
            numeroCompletamenti=d, percentualeCompletamento=completion_rate(d, n))
            for m,c,n,d in report(db,employee_id,category,month,start,end)]
