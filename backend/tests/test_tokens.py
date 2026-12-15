from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from time import time

import jwt
from fastapi.testclient import TestClient
from app import config
from app.main import app

BASE = "/api/utenti/"


def sign_in(client):
    response = client.post(BASE + "login", json={"email": "academy@example.com", "password": "Academy123!"})
    assert response.status_code == 200 and not response.cookies
    assert response.headers["cache-control"] == "no-store"
    return response.json()


def me(client, raw):
    return client.get(BASE + "me", headers={"Authorization": "Bearer " + raw})


def renew(client, raw):
    return client.post(BASE + "refresh", json={"refresh_token": raw})


def test_tokens(client):
    pair = sign_in(client)
    a, r = pair["access_token"], pair["refresh_token"]
    assert pair["token_type"] == "bearer" and pair["expires_in"] == config.minutes * 60
    assert me(client, a).json() == pair["user"]
    client.cookies.set("session", a)
    assert client.get(BASE + "me").status_code == 401
    for kind, raw, secret, duration in [
        ("access", a, config.access_secret, config.minutes * 60),
        ("refresh", r, config.refresh_secret, config.days * 86400),
    ]:
        claims = jwt.decode(raw, secret, algorithms=["HS256"])
        assert claims["sub"] == str(pair["user"]["id"]) and claims["type"] == kind
        assert claims["exp"] - claims["iat"] == duration
        check = me if kind == "access" else renew
        for invalid in [raw + "x", raw + "=", "bad", r if kind == "access" else a]:
            response = check(client, invalid)
            assert response.status_code == 401
            if kind == "access":
                assert response.headers["www-authenticate"] == "Bearer"
        for change in [{"iat": 1, "exp": int(time()) - 1}, {"type": "wrong"}, {"jti": None}]:
            invalid = jwt.encode(claims | change, secret, algorithm="HS256")
            assert check(client, invalid).status_code == 401


def test_rotation_logout(client):
    pair = sign_in(client)
    old = pair["refresh_token"]
    result = renew(client, old)
    assert result.status_code == 200
    new = result.json()
    assert all(pair[k] != new[k] for k in ("access_token", "refresh_token"))
    assert renew(client, old).status_code == 401
    assert me(client, new["access_token"]).status_code == 200
    body = {"refresh_token": new["refresh_token"]}
    assert client.post(BASE + "logout", json=body, headers={"Authorization": "Bearer invalid"}).status_code == 204
    assert renew(client, body["refresh_token"]).status_code == 401
    assert client.post(BASE + "logout", json=body).status_code == 401


def test_concurrent_refresh():
    # Connessioni distinte con commit effettivo su academy_test.
    barrier = Barrier(2)
    with TestClient(app) as client:
        raw = sign_in(client)["refresh_token"]

        def attempt(_):
            barrier.wait(timeout=10)
            return renew(client, raw)

        with ThreadPoolExecutor(2) as pool:
            responses = list(pool.map(attempt, range(2)))
        assert sorted(r.status_code for r in responses) == [200, 401]
        latest = next(r.json()["refresh_token"] for r in responses if r.status_code == 200)
        assert client.post(BASE + "logout", json={"refresh_token": latest}).status_code == 204


def test_cors(client):
    response = client.options(BASE + "me", headers={
        "Origin": config.origin, "Access-Control-Request-Method": "GET",
        "Access-Control-Request-Headers": "authorization",
    })
    assert response.status_code == 200
    assert "authorization" in response.headers["access-control-allow-headers"].lower()


def test_failed_rotation_rolls_back(client, monkeypatch):
    from app.auth import tokens
    from fastapi import HTTPException

    raw = sign_in(client)["refresh_token"]

    def fail_signature(*args, **kwargs):
        raise HTTPException(500, "Errore simulato")

    with monkeypatch.context() as patch:
        patch.setattr(tokens.jwt, "encode", fail_signature)
        assert renew(client, raw).status_code == 500
    assert renew(client, raw).status_code == 200


def test_openapi_bearer(client):
    spec = client.get("/openapi.json").json()
    assert spec["components"]["securitySchemes"] == {
        "BearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
    }
    for path, methods in spec["paths"].items():
        for op in methods.values():
            if path == "/health" or path in {BASE + x for x in ("login", "refresh", "logout", "signup")}:
                assert not op.get("security")
            else:
                assert op["security"] == [{"BearerAuth": []}]
                assert "401" in op["responses"]
