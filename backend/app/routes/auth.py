from fastapi import APIRouter

from app.dependencies import DB, Current
from app.schemas.auth import LoginResult, TokenPair, RefreshRequest
from app.schemas.user import Login, Person
from app.services import auth as service

router = APIRouter()


@router.post("/utenti/login", response_model=LoginResult)
def login(data: Login, db: DB):
    return service.login(db, data)


@router.post("/utenti/refresh", response_model=TokenPair)
def refresh(data: RefreshRequest, db: DB):
    return service.refresh(db, data.refresh_token)


@router.get("/utenti/me", response_model=Person)
def me(user: Current):
    return user


@router.post("/utenti/logout", status_code=204)
def logout(data: RefreshRequest, db: DB):
    service.logout(db, data.refresh_token)
