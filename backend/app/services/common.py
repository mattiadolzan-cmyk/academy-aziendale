from fastapi import HTTPException


def period(start, end):
    if start and end and end < start:
        raise HTTPException(422, "Intervallo di date non valido")


def update(row, data):
    for field, value in data.model_dump().items():
        setattr(row, field, value)
    return row
