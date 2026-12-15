from typing import Literal

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import IntegrityError

from . import config, errors
from .middleware import csrf
from .openapi import describe
from .routes import auth, user, employee, course, assignment, statistics


servers = [{"url": "/","description": "Origine corrente della API"}]
if config.env != "production":
    servers = [
        {"url": "http://localhost:8000", "description": "Sviluppo locale"},
        {"url": "https://{host}", "description": "Render (sostituire host con il dominio assegnato)",
         "variables": {"host": {"default": "api.example.invalid"}}},
    ]

app = FastAPI(title="Academy aziendale", servers=servers,
              description="Eseguire POST /api/utenti/login e incollare access_token in Authorize senza prefisso. "
                          "Usare refresh_token nel corpo di refresh o logout. Dopo il rinnovo sostituire entrambi i token.")
app.add_middleware(CORSMiddleware, allow_origins=[config.origin],
                   allow_methods=["GET", "POST", "PUT", "DELETE"], allow_headers=["Content-Type", "Authorization"])
app.middleware("http")(csrf)
app.add_exception_handler(RequestValidationError, errors.validation)
app.add_exception_handler(IntegrityError, errors.conflict)
app.add_exception_handler(Exception, errors.internal)

for module in (auth, user, employee, course, assignment, statistics):
    app.include_router(module.router, prefix="/api")


@app.get("/health", tags=["Infrastruttura"], summary="Stato del servizio")
def health() -> dict[str, Literal["ok"]]:
    """Controllo pubblico del processo. Non interroga il database."""
    return {"status": "ok"}


app.openapi_schema = describe(app.openapi())
