from .common import Schema


class Summary(Schema):
    mese: str
    categoria: str
    numeroAssegnazioni: int
    numeroCompletamenti: int
    percentualeCompletamento: float
