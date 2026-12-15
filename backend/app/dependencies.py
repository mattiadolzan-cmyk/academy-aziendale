from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import PositiveInt
from sqlalchemy.orm import Session

from app.auth.tokens import decode, unauthorized
from app.database import connection
from app.errors import forbid
from app.models import User, Assignment, ADMIN, EMP
from app.repositories import common as repo, user as users

DB = Annotated[Session, Depends(connection)]
bearer = HTTPBearer(scheme_name="BearerAuth", bearerFormat="JWT", auto_error=False)


def current(db: DB, credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if not credentials:
        unauthorized("access")
    claims = decode(credentials.credentials, "access")
    user = users.find(db, int(claims["sub"]))
    if user is None:
        unauthorized("access")
    return user


Current = Annotated[User, Depends(current)]


def role(expected):
    def check(user: Current):
        if user.ruolo != expected:
            forbid()
        return user
    return check

Manager = Annotated[User, Depends(role(ADMIN))]
Employee = Annotated[User, Depends(role(EMP))]


def owned(id: PositiveInt, db: DB, user: Current, request: Request):
    row = repo.get(db, Assignment, id, request.method == "PUT")
    if user.ruolo == EMP and row.dipendente_id != user.id:
        forbid()
    return row

Owned = Annotated[Assignment, Depends(owned)]
