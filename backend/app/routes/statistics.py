from datetime import date

from fastapi import APIRouter, Query
from pydantic import PositiveInt

from app.dependencies import DB, Manager
from app.schemas.statistics import Summary
from app.services import statistics as service

router = APIRouter()


@router.get("/statistiche/academy", response_model=list[Summary])
def statistiche(db: DB, admin: Manager, categoria: str | None = None, dipendenteId: PositiveInt | None = None,
                mese: str | None = Query(None, pattern=r"^[0-9]{4}-(0[1-9]|1[0-2])$"),
                dataDa: date | None = None, dataA: date | None = None):
    return service.statistics(db, dipendenteId, categoria, mese, dataDa, dataA)
