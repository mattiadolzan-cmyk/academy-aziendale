from unicodedata import category
from argon2 import PasswordHasher
from pydantic_core import PydanticCustomError

PASSWORD_RULES = (
    "Da 8 a 512 caratteri, almeno una lettera maiuscola e almeno un numero "
    "o un carattere speciale (punteggiatura o simbolo)."
)


def validate_password(value: str) -> str:
    missing = []
    if not any(category(char) == "Lu" for char in value):
        missing.append("una lettera maiuscola")
    if not any(category(char)[0] in "NPS" for char in value):
        missing.append("un numero o un carattere speciale")
    if missing:
        raise PydanticCustomError("password_policy", "La password deve contenere almeno " + " e ".join(missing) + ".")
    return value


hasher = PasswordHasher()
