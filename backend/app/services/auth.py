from datetime import datetime, timedelta, timezone
from uuid import uuid4

from argon2.exceptions import VerificationError
from fastapi import HTTPException

from app import config
from app.auth.password import hasher
from app.auth.tokens import decode, sign, unauthorized
from app.repositories import user as users, refresh_token as refreshes


def authenticate(db, credentials):
    user = users.by_email(db, credentials.email)
    try:
        if user and hasher.verify(user.password_hash, credentials.password):
            return user
    except VerificationError:
        pass
    raise HTTPException(401, "Credenziali non valide")


def issue(db, user_id, previous=None):
    now = datetime.now(timezone.utc).replace(microsecond=0)
    access_exp = now + timedelta(minutes=config.minutes)
    refresh_exp = now + timedelta(days=config.days)
    row = refreshes.register(db, user_id, uuid4().hex, now, refresh_exp, previous)
    pair = {
        "access_token": sign(user_id, "access", now, access_exp, uuid4().hex),
        "refresh_token": sign(user_id, "refresh", now, refresh_exp, row.jti),
        "token_type": "bearer",
        "expires_in": config.minutes * 60,
    }
    db.commit()
    return pair


def consume_refresh(db, raw):
    claims = decode(raw, "refresh")
    # Il blocco dura fino al commit di issue o logout. Il secondo client vede la revoca.
    row = refreshes.lock_refresh(db, claims["jti"])
    now = datetime.now(timezone.utc)
    if (row is None or row.revoked_at is not None or row.expires_at <= now
            or row.utente_id != int(claims["sub"]) or row.utente is None):
        unauthorized("refresh")
    row.revoked_at = now
    return row


def login(db, data):
    user = authenticate(db, data)
    return {**issue(db, user.id), "user": user}


def refresh(db, raw):
    previous = consume_refresh(db, raw)
    return issue(db, previous.utente_id, previous)


def logout(db, raw):
    consume_refresh(db, raw)
    db.commit()
