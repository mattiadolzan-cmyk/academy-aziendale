from fastapi import HTTPException

from app.auth.password import hasher
from app.models import User, EMP
from app.repositories import user as users, common as repo
from app.schemas.user import Signup, Role


def create_user(db, data: Signup, role: Role):
    if users.by_email(db, data.email):
        raise HTTPException(409, "Email già registrata")
    user = User(nome=data.nome, cognome=data.cognome, email=data.email,
                ruolo=role, password_hash=hasher.hash(data.password))
    return repo.save(db, user)


def employees(db):
    return users.employees(db)


def employee(db, key):
    user = repo.get(db, User, key)
    if user.ruolo != EMP:
        raise HTTPException(422, "Seleziona un dipendente")
    return user
