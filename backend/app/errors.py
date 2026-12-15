from fastapi import HTTPException
from fastapi.responses import JSONResponse


def forbid():
    raise HTTPException(403, "Operazione non autorizzata")


def error(code, message):
    return JSONResponse({"detail":message},status_code=code)


async def validation(request, exc):
    first = exc.errors()[0]
    if first["type"] == "password_policy":
        return error(422, first["msg"])
    if first["loc"][-1] == "password":
        if first["type"] == "string_too_short" and first["ctx"]["min_length"] == 8:
            return error(422, "La password deve contenere almeno 8 caratteri.")
        if first["type"] == "string_too_long":
            return error(422, "La password non può superare 512 caratteri.")
    if "scadenza precede" in first["msg"]:
        return error(422,"La data di scadenza non può precedere la data di assegnazione")
    return error(422,"Valore mancante o non valido per "+str(first["loc"][-1]))


async def conflict(request, exc):
    if getattr(exc.orig,"sqlstate",None) == "23503":
        return error(409,"Impossibile eliminare il corso con assegnazioni collegate")
    return error(409,"Dati in conflitto con un record esistente")


async def internal(request, exc):
    return error(500,"Errore interno del server")
