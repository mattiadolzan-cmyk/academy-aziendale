"""Verifiche locali della configurazione Render, sempre su academy_test."""
from contextlib import nullcontext
from types import SimpleNamespace
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect, text

from app import config, database
from app.database import Session, engine
from scripts.seed import seed, academy_password
from app.services.auth import authenticate
from app.schemas.user import Login
from fastapi import HTTPException
from scripts import start_render
from unittest.mock import Mock


@pytest.mark.parametrize("secret", [None, "Academy123!", "lowercaseonly123456", "OnlyLettersWithoutDigits"])
def test_production_secret_required(monkeypatch, secret):
    monkeypatch.setattr(config, "env", "production")
    monkeypatch.delenv("DEMO_ACADEMY_PASSWORD", raising=False)
    if secret:
        monkeypatch.setenv("DEMO_ACADEMY_PASSWORD", secret)
    with pytest.raises(RuntimeError, match="DEMO_ACADEMY_PASSWORD"):
        academy_password()


@pytest.mark.parametrize("enabled", [True, False])
def test_render_start(monkeypatch, enabled):
    monkeypatch.setattr(config, "env", "production")
    monkeypatch.setattr(config, "seed_demo", enabled)
    monkeypatch.setenv("PORT", "15555")
    calls = Mock()
    monkeypatch.setattr(command, "upgrade", calls.upgrade)
    monkeypatch.setattr(start_render, "seed", calls.seed)
    monkeypatch.setattr(start_render.uvicorn, "run", calls.run)
    start_render.main()
    assert [c[0] for c in calls.mock_calls] == (["upgrade", "seed", "run"] if enabled else ["upgrade", "run"])
    assert calls.upgrade.call_args.args[1] == "head"
    calls.run.assert_called_once_with("app.main:app", host="0.0.0.0", port=15555, access_log=False)


@pytest.mark.parametrize("scheme", ["postgres", "postgresql", "postgresql+psycopg"])
def test_render_url(scheme):
    url = config.database_url(
        scheme + "://demo:a%40b%23c@db.internal:5432/academy_xyz?sslmode=require&connect_timeout=8",
        "production",
    )
    assert url.drivername == "postgresql+psycopg"
    assert url.database == "academy_xyz" and url.host == "db.internal"
    assert url.password == "a@b#c"
    assert dict(url.query) == {"sslmode": "require", "connect_timeout": "8"}


@pytest.mark.parametrize("origin", ["*", "https://*.example.org", "http://example.org", "https://example.org/api",
                                    "https://first.invalid,https://second.invalid", "https://example.org:abc"])
def test_invalid_origin(origin):
    with pytest.raises(RuntimeError):
        config.https_origin(origin)


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200 and response.json() == {"status": "ok"}
    assert "security" not in client.get("/openapi.json").json()["paths"]["/health"]["get"]


def test_proxy_origin(client, monkeypatch):
    monkeypatch.setattr(config, "api_origin", "https://api.example.invalid")
    path = "/api/utenti/login"
    response = client.post(path, headers={"Origin": config.api_origin}, json={})
    assert response.status_code == 422
    blocked = client.post(path, headers={"Origin": "https://untrusted.invalid"}, json={})
    assert blocked.status_code == 403


def test_empty_schema_migrations_and_seed(monkeypatch):
    # Il DDL PostgreSQL e i dati rimangono nella transazione esterna, poi annullata.
    assert engine.url.database == "academy_test"
    schema = "demo_" + uuid4().hex
    with engine.connect() as conn:
        transaction = conn.begin()
        try:
            conn.execute(text(f"CREATE SCHEMA {schema}"))
            conn.execute(text(f"SET LOCAL search_path TO {schema}"))
            assert inspect(conn).get_table_names(schema=schema) == []
            monkeypatch.setattr(database, "engine", SimpleNamespace(connect=lambda: nullcontext(conn)))
            monkeypatch.setattr(config, "env", "production")
            secret = "A1" + uuid4().hex
            monkeypatch.setenv("DEMO_ACADEMY_PASSWORD", secret)
            for attempt in range(2):
                if attempt:
                    monkeypatch.delenv("DEMO_ACADEMY_PASSWORD")
                command.upgrade(Config("alembic.ini"), "head")
                assert conn.scalar(text("SELECT version_num FROM alembic_version")) == "002"
                with Session(bind=conn, join_transaction_mode="create_savepoint") as db:
                    with db.begin():
                        seed(db)
                        db.flush()
                        for email in ("academy@example.com", "paolo.serra@example.com"):
                            admin = authenticate(db, Login(email=email, password=secret))
                            assert admin.ruolo == "REFERENTE_ACADEMY"
                            with pytest.raises(HTTPException) as exc:
                                authenticate(db, Login(email=email, password="Academy123!"))
                            assert exc.value.status_code == 401
                        employee = authenticate(db, Login(email="mario.rossi@example.com", password="Dipendente123!"))
                        assert employee.ruolo == "DIPENDENTE"
                for table, count in {"utenti": 8, "corsi_academy": 12,
                                     "assegnazioni_corsi": 42, "refresh_tokens": 0}.items():
                    assert conn.scalar(text(f"SELECT count(*) FROM {table}")) == count
        finally:
            transaction.rollback()
