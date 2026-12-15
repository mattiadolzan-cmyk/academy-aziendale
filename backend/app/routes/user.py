from fastapi import APIRouter

from app.dependencies import DB, Manager
from app.models import EMP
from app.schemas.common import ApiError
from app.schemas import user as s
from app.services import user as service

router = APIRouter()


@router.post("/utenti/signup", response_model=s.Person, status_code=201,
             summary="Registrazione autonoma", tags=["Autenticazione e utenti"],
             responses={
                 409: {"model": ApiError, "description": "Email già registrata"},
                 422: {"model": ApiError, "description": "Campi non validi o non consentiti"},
                 403: {"model": ApiError, "description": "Origine non consentita"},
             })
def signup(data: s.Signup, db: DB):
    """Accesso pubblico. Crea un DIPENDENTE senza aprire una sessione.
    Il campo ruolo è vietato. Dopo la registrazione usare POST /api/utenti/login.
    """
    return service.create_user(db, data, EMP)


@router.post("/utenti/register", response_model=s.Person, status_code=201,
             summary="Creazione utente riservata al referente",
             responses={422: {"model": ApiError, "description": "Dati o password non validi"}})
def registra(data: s.Register, db: DB, admin: Manager):
    return service.create_user(db, data, data.ruolo)
