from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from app.database import engine

try:
    with engine.connect() as conn:
        assert conn.scalar(text("select 1")) == 1
        if not conn.scalar(text("select has_schema_privilege('public','usage')")):
            raise SystemExit("Permesso USAGE mancante sullo schema public")
        print("Connessione PostgreSQL riuscita")
except SQLAlchemyError:
    raise SystemExit("Connessione fallita. Controllare DATABASE_URL, servizio PostgreSQL e permessi.") from None