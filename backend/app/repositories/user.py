from sqlalchemy import select

from app.models import User, EMP


def by_email(db, email):
    return db.scalar(select(User).where(User.email == email))


def employees(db):
    return db.scalars(select(User).where(User.ruolo == EMP).order_by(User.cognome)).all()


def find(db, user_id):
    return db.get(User, user_id)
