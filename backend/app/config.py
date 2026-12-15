import os
from pathlib import Path
from urllib.parse import urlsplit
from dotenv import dotenv_values
from sqlalchemy.engine import make_url

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
# Un processo cloud non deve ereditare i valori dello sviluppo locale.
values = {} if os.getenv("APP_ENV") == "production" else dotenv_values(
    ENV_FILE, encoding="utf-8-sig", interpolate=False
)
values.pop("POSTGRES_PASSWORD", None)

def setting(name, default=None):
    value = os.getenv(name) or values.get(name) or default
    if not value:
        raise RuntimeError(f"{name} mancante. Controllare le variabili del servizio o backend/.env.")
    return value

env = setting("APP_ENV", "development")


def database_url(raw, environment):
    try:
        parsed = make_url(raw)
    except Exception:
        raise RuntimeError("DATABASE_URL non valido. Verificare la codifica URL.") from None
    if parsed.drivername not in {"postgres", "postgresql", "postgresql+psycopg"}:
        raise RuntimeError("DATABASE_URL deve usare PostgreSQL")
    if not parsed.database or not parsed.username or parsed.username == "postgres":
        raise RuntimeError("Indicare un database e un utente PostgreSQL dedicato")
    if environment == "production":
        if not parsed.host:
            raise RuntimeError("Indicare un host PostgreSQL per la produzione")
    elif parsed.database != "academy":
        raise RuntimeError("In locale configurare il database academy")
    return parsed.set(drivername="postgresql+psycopg",
                      database="academy_test" if environment == "test" else parsed.database)


def https_origin(value):
    origin = value.rstrip("/")
    try:
        parts = urlsplit(origin)
        port = parts.port
    except ValueError:
        raise RuntimeError("Origine HTTPS non valida") from None
    if (parts.scheme != "https" or not parts.hostname or parts.path or parts.username is not None
            or parts.query or parts.fragment or port == 0 or "," in origin or "*" in origin or any(c.isspace() for c in origin)):
        raise RuntimeError("Indicare una singola origine HTTPS senza percorso")
    return origin


url = database_url(setting("DATABASE_URL"), env)
access_secret = setting("JWT_ACCESS_SECRET")
refresh_secret = setting("JWT_REFRESH_SECRET")
algorithm = setting("JWT_ALGORITHM", "HS256")
if algorithm != "HS256" or access_secret == refresh_secret or any(
    len(key.strip()) < 32 or key.startswith("replace_with_") for key in (access_secret, refresh_secret)
):
    raise RuntimeError("Usare HS256 e due segreti JWT distinti di almeno 32 caratteri casuali")


def lifetime(name, default, limit):
    value = setting(name, default)
    if not value.isdecimal() or not 1 <= int(value) <= limit:
        raise RuntimeError(f"{name} deve essere compreso tra 1 e {limit}")
    return int(value)


minutes = lifetime("ACCESS_TOKEN_EXPIRE_MINUTES", "15", 525600)
days = lifetime("REFRESH_TOKEN_EXPIRE_DAYS", "7", 3650)
if env == "production":
    origin = https_origin(setting("FRONTEND_URL"))
else:
    origin = setting("FRONTEND_URL", "http://localhost:5173").rstrip("/")

# Render termina TLS prima di inoltrare le richieste a Uvicorn.
external_url = os.getenv("RENDER_EXTERNAL_URL")
api_origin = https_origin(external_url) if env == "production" and external_url else None
seed_flag = setting("SEED_DEMO_DATA", "false").lower()
if seed_flag not in {"true", "false"}:
    raise RuntimeError("SEED_DEMO_DATA deve essere true o false")
seed_demo = seed_flag == "true"
