from base64 import urlsafe_b64decode, urlsafe_b64encode

import jwt
from fastapi import HTTPException

from app import config


def sign(user_id, kind, now, expiry, jti):
    key = config.access_secret if kind == "access" else config.refresh_secret
    claims = {"sub": str(user_id), "type": kind, "iat": now, "exp": expiry, "jti": jti}
    return jwt.encode(claims, key, algorithm=config.algorithm)


def unauthorized(kind):
    if kind == "access":
        raise HTTPException(401, "Sessione scaduta o non valida", headers={"WWW-Authenticate": "Bearer"})
    raise HTTPException(401, "Refresh token scaduto, revocato o non valido")


def decode(raw, kind):
    key = config.access_secret if kind == "access" else config.refresh_secret
    try:
        # Accetta solo la rappresentazione Base64URL canonica della firma HS256.
        signature = raw.rsplit(".", 1)[-1]
        if len(signature) != 43 or urlsafe_b64encode(urlsafe_b64decode(signature + "=")).decode().rstrip("=") != signature:
            unauthorized(kind)
        claims = jwt.decode(raw, key, algorithms=[config.algorithm],
                            options={"require": ["sub", "type", "iat", "exp", "jti"]})
        if (claims["type"] == kind and isinstance(claims["sub"], str)
                and 0 < int(claims["sub"]) <= 2147483647
                and type(claims["iat"]) is int and type(claims["exp"]) is int
                and len(claims["jti"]) == 32 and claims["iat"] < claims["exp"]):
            return claims
    except (jwt.InvalidTokenError, ValueError, TypeError, OverflowError):
        pass
    unauthorized(kind)
