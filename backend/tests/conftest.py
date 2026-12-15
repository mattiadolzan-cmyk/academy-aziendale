import os
os.environ["APP_ENV"] = "test"

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from app.database import Session, engine, connection
from app.main import app
from scripts.seed import seed

@pytest.fixture(scope="session",autouse=True)
def prepare():
    if engine.url.database != "academy_test":
        raise RuntimeError("Database di test obbligatorio")
    command.upgrade(Config("alembic.ini"),"head")
    with Session.begin() as db:
        seed(db)
        seed(db)

@pytest.fixture
def db():
    with engine.connect() as conn:
        transaction = conn.begin()
        with Session(bind=conn,join_transaction_mode="create_savepoint") as session:
            yield session
        transaction.rollback()

@pytest.fixture
def client(db):
    def override():
        try:
            yield db
        except Exception:
            db.rollback()
            raise
    app.dependency_overrides[connection] = override
    try:
        with TestClient(app) as c:
            yield c
    finally:
        app.dependency_overrides.clear()

def login(c, name):
    r = c.post("/api/utenti/login",json={"email":name+"@example.com",
               "password":"Academy123!" if name=="academy" else "Dipendente123!"})
    assert r.status_code == 200 and "password_hash" not in r.text
    data = r.json()
    c.headers["Authorization"] = "Bearer " + data["access_token"]
    c.refresh_token = data["refresh_token"]
    return data["user"]

@pytest.fixture
def admin(client):
    login(client,"academy")
    return client

@pytest.fixture
def mario(client):
    login(client,"mario.rossi")
    return client