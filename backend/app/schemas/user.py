from typing import Annotated, Literal
from pydantic import AfterValidator, EmailStr, Field, field_validator

from app.auth.password import PASSWORD_RULES, validate_password
from .common import Name, Schema


Role = Literal["DIPENDENTE","REFERENTE_ACADEMY"]


class Login(Schema):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=1, max_length=512)

    @field_validator("email")
    @classmethod
    def normalize(cls, value):
        return value.strip().lower()

NewPassword = Annotated[
    str,
    Field(min_length=8, max_length=512, description=PASSWORD_RULES,
          json_schema_extra={"format": "password", "writeOnly": True}),
    AfterValidator(validate_password),
]


class Signup(Login):
    password: NewPassword
    nome: Name
    cognome: Name


class Register(Signup):
    ruolo: Role = "DIPENDENTE"


class Person(Schema):
    id: int
    nome: str
    cognome: str
    email: str
    ruolo: Role
