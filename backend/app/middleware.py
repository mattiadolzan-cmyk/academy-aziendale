from fastapi import Request

from . import config
from .errors import error


async def csrf(request: Request, call_next):
    if request.method in {"POST","PUT","DELETE","PATCH"}:
        origin = request.headers.get("origin")
        if origin and origin not in {config.origin, config.api_origin or str(request.base_url).rstrip("/")}:
            return error(403,"Origine non consentita")
        if not origin and request.headers.get("sec-fetch-site") not in {None,"same-origin"}:
            return error(403,"Origine non verificabile")
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response
