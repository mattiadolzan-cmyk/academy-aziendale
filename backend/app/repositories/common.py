from fastapi import HTTPException


def get(db, model, key, lock=False):
    row = db.get(model, key, with_for_update=lock)
    if row is None:
        raise HTTPException(404, "Risorsa non trovata")
    return row


def save(db, row):
    db.add(row)
    db.commit()
    return row
