import pytest
from app.repositories import user as repository
from app.auth.password import hasher

PUBLIC = "/api/utenti/signup"
ADMIN = "/api/utenti/register"
DATA = dict(nome="Sara", cognome="Prova", email="Signup.Test@example.com", password="SoloTest123!")


def test_signup_and_login(client, db):
    response = client.post(PUBLIC, json=DATA)
    assert response.status_code == 201
    profile = response.json()
    assert profile["ruolo"] == "DIPENDENTE"
    assert profile["email"] == DATA["email"].lower()
    assert "password" not in response.text
    user = repository.by_email(db, profile["email"])
    assert user.password_hash.startswith("$argon2")
    assert hasher.verify(user.password_hash, DATA["password"])
    assert client.get("/api/utenti/me").status_code == 401
    duplicate = client.post(PUBLIC, json=DATA | {"email": DATA["email"].upper()})
    assert duplicate.status_code == 409
    credentials = {"email": DATA["email"], "password": DATA["password"]}
    result = client.post("/api/utenti/login", json=credentials).json()
    assert result["user"] == profile
    client.headers["Authorization"] = "Bearer " + result["access_token"]
    assert client.get("/api/utenti/me").json() == profile
    assert client.post(ADMIN, json=DATA).status_code == 403
    assert client.get("/api/statistiche/academy").status_code == 403


@pytest.mark.parametrize("change", [
    {"ruolo": "REFERENTE_ACADEMY"}, {"ruolo": "DIPENDENTE"},
    {"nome": "  "}, {"cognome": ""}, {"email": "invalida"},
    {"password": ""}, {"password": "x" * 513}, {"id": 5},
])
def test_signup_rejects_invalid_fields(client, change):
    assert client.post(PUBLIC, json=DATA | change).status_code == 422


def test_registration_permissions(client, admin):
    # La fixture admin autentica lo stesso client come referente.
    assert admin.post(PUBLIC, json=DATA | {"ruolo": "REFERENTE_ACADEMY"}).status_code == 422
    response = admin.post(ADMIN, json=DATA | {"ruolo": "REFERENTE_ACADEMY"})
    assert response.status_code == 201
    assert response.json()["ruolo"] == "REFERENTE_ACADEMY"
    assert admin.post(PUBLIC, json=DATA).status_code == 409
    assert admin.post("/api/utenti/logout", json={"refresh_token": admin.refresh_token}).status_code == 204
    del admin.headers["Authorization"]
    assert client.post(ADMIN, json=DATA).status_code == 401
