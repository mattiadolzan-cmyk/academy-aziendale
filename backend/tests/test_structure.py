"""Contratti comuni e integrazione dei moduli dopo la separazione per dominio."""
from sqlalchemy import inspect

from app.models import Base
from app.repositories import user
from app.routes import assignment, auth, course, employee, statistics, user as user_routes
from app.services import assignment as assignments, course as courses


def test_routes_registered_once(client):
    routes = [(method.lower(), "/api" + route.path)
              for module in (auth, user_routes, employee, course, assignment, statistics)
              for route in module.router.routes for method in route.methods]
    exposed = {(method, path) for path, methods in client.get("/openapi.json").json()["paths"].items()
               if path.startswith("/api/") for method in methods}
    assert len(routes) == len(exposed) == 21
    assert set(routes) == exposed


def test_models_match_database(db):
    inspector = inspect(db.connection())
    assert set(Base.metadata.tables) == {"utenti", "corsi_academy", "assegnazioni_corsi", "refresh_tokens"}
    for name, table in Base.metadata.tables.items():
        assert set(table.columns.keys()) == {col["name"] for col in inspector.get_columns(name)}


def test_employee_scope_in_services(db):
    mario = user.by_email(db, "mario.rossi@example.com")
    rows = assignments.search(db, mario, None, None, None, None, None, None)
    assert rows and all(row.dipendente_id == mario.id for row in rows)
    assert {row.corso_id for row in rows} == {course.id for course in courses.catalog(db, mario)}
