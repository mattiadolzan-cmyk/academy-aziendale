"""Avvio Linux dal rootDir backend. Nessuna dipendenza dagli script Windows."""
import os

import uvicorn
from alembic import command
from alembic.config import Config

from app import config
from app.database import Session
from scripts.seed import seed


def main():
    if config.env != "production":
        raise SystemExit("Impostare APP_ENV=production per il servizio Render")
    port = int(os.environ.get("PORT", "10000"))
    if not 1 <= port <= 65535:
        raise SystemExit("PORT non valida")

    print("Verifica migrazioni Alembic", flush=True)
    command.upgrade(Config("alembic.ini"), "head")
    if config.seed_demo:
        print("Inizializzazione dimostrativa autorizzata", flush=True)
        with Session.begin() as db:
            seed(db)
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, access_log=False)


if __name__ == "__main__":
    main()
