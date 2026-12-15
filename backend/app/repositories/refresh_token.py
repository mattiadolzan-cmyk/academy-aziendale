from sqlalchemy import select

from app.models import RefreshToken


def lock_refresh(db, jti):
    return db.scalar(select(RefreshToken).where(RefreshToken.jti == jti).with_for_update())


def register(db, user_id, jti, now, expires_at, previous):
    row = RefreshToken(utente_id=user_id, jti=jti, created_at=now, expires_at=expires_at)
    db.add(row)
    db.flush()
    if previous is not None:
        previous.replaced_by = row.id
    return row
