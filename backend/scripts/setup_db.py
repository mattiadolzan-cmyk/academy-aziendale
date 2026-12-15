"""Preparazione locale idempotente. Nessuna modifica ai ruoli esistenti."""
import secrets
from pathlib import Path
from dotenv import dotenv_values, set_key
import psycopg
from psycopg import sql
from sqlalchemy.engine import URL, make_url

path = Path(__file__).resolve().parents[1] / ".env"
if not path.exists():
    path.write_text((path.parent / ".env.example").read_text(), encoding="utf-8")
values = dotenv_values(path, encoding="utf-8-sig", interpolate=False)
for key in ("JWT_ACCESS_SECRET", "JWT_REFRESH_SECRET"):
    if not values.get(key) or values[key].startswith("replace_with_"):
        set_key(path, key, secrets.token_urlsafe(48))
admin_password = values.get("POSTGRES_PASSWORD")
raw = values.get("DATABASE_URL")
if not admin_password:
    if raw:
        raise SystemExit(0)
    raise SystemExit("Compilare POSTGRES_PASSWORD in backend/.env e ripetere setup.ps1")

try:
    with psycopg.connect(host="localhost", port=5432, dbname="postgres", user="postgres",
                         password=admin_password, connect_timeout=5, autocommit=True) as db:
        role = "academy_user"
        if raw:
            url = make_url(raw)
            if url.host != "localhost" or url.port != 5432 or url.username != role:
                raise SystemExit("Per configurazioni personalizzate lasciare vuota POSTGRES_PASSWORD dopo aver creato i database.")
        if not db.execute("SELECT 1 FROM pg_roles WHERE rolname=%s",(role,)).fetchone():
            password = url.password if raw else secrets.token_urlsafe(32)
            if not password:
                raise SystemExit("Password del ruolo applicativo mancante")
            db.execute(sql.SQL("CREATE ROLE academy_user LOGIN PASSWORD {}").format(sql.Literal(password)))
            if not raw:
                url = URL.create("postgresql+psycopg",role,password,"localhost",5432,"academy")
                set_key(path,"DATABASE_URL",url.render_as_string(hide_password=False))
        elif not raw:
            raise SystemExit("Ruolo academy_user esistente. Specificare DATABASE_URL senza cambiare la password del ruolo.")
        for name in ("academy", "academy_test"):
            if not db.execute("SELECT 1 FROM pg_database WHERE datname=%s", (name,)).fetchone():
                db.execute(sql.SQL("CREATE DATABASE {} OWNER academy_user").format(sql.Identifier(name)))
except Exception as exc:
    raise SystemExit("Configurazione PostgreSQL fallita. Verificare servizio, credenziali e permessi ("+type(exc).__name__+")") from None
print("Database disponibili")
