from decimal import Decimal
from typing import Annotated
from pydantic import Field, StrictBool, StringConstraints

from .common import Name, Schema


class CourseCreate(Schema):
    titolo: Annotated[str, StringConstraints(strip_whitespace=True,min_length=1,max_length=255)]
    descrizione: str | None = None
    categoria: Name
    durata_ore: Decimal = Field(gt=0,max_digits=6,decimal_places=2)
    obbligatorio: StrictBool = False
    attivo: StrictBool = True


class CourseEdit(CourseCreate):
    attivo: StrictBool
    obbligatorio: StrictBool


class CourseOut(CourseCreate):
    id: int
