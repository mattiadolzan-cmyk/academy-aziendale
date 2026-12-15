"""Regole deterministiche condivise tra seed, API e statistiche."""
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

FINAL = {"COMPLETATO", "ANNULLATO"}

def effective_state(status: str | None, due: date, today: date) -> str:
    if status in FINAL:
        return status
    return "SCADUTO" if due < today else "ASSEGNATO"

def completion_rate(completed: int, total: int) -> Decimal:
    if total == 0:
        return Decimal("0.00")
    return (Decimal(completed * 100) / total).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)