import pytest
from app.models import User, EMP
from app.auth.password import hasher

DATA = dict(nome="Mario", cognome="Prova", email="policy@example.com")


@pytest.mark.parametrize("endpoint", ["signup", "register"])
@pytest.mark.parametrize("password,reason", [
    ("Mario123", None),
    ("Marioabc!", None),
    ("Mario123!", None),
    ("mario123", "maiuscola"),
    ("Marioabc", "numero o un carattere speciale"),
    ("Mario1", "8 caratteri"),
    ("Marioabc ", "numero o un carattere speciale"),
    ("Èsempio!", None),
    ("A1" + "x" * 511, "512 caratteri"),
])
def test_new_password(request, endpoint, password, reason):
    client = request.getfixturevalue("admin" if endpoint == "register" else "client")
    response = client.post("/api/utenti/" + endpoint, json=DATA | {"password": password})
    if reason is None:
        assert response.status_code == 201
    else:
        assert response.status_code == 422
        assert reason in response.json()["detail"]
    assert password not in response.text


def test_legacy_login(client, db):
    old_hash = hasher.hash("breve")
    user = User(**DATA, ruolo=EMP, password_hash=old_hash)
    db.add(user)
    db.commit()
    response = client.post("/api/utenti/login", json={"email": DATA["email"], "password": "breve"})
    assert response.status_code == 200
    db.refresh(user)
    assert user.password_hash == old_hash
