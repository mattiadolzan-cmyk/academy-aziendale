from datetime import date
from decimal import Decimal
import unittest
from app.domain import effective_state, completion_rate

class DomainTest(unittest.TestCase):
    def setUp(self):
        self.today = date(2026, 1, 1)
        self.past = date(2025, 12, 31)
        self.future = date(2026, 1, 2)

    def test_scadenza_oggi(self):
        self.assertEqual(effective_state(None, self.today, self.today), "ASSEGNATO")

    def test_cambio_anno(self):
        self.assertEqual(effective_state("ASSEGNATO", self.past, self.today), "SCADUTO")

    def test_proroga(self):
        self.assertEqual(effective_state("SCADUTO", self.future, self.today), "ASSEGNATO")

    def test_stati_finali(self):
        for status in ("COMPLETATO","ANNULLATO"):
            for due in (self.past, self.future):
                self.assertEqual(effective_state(status, due, self.today), status)

    def test_arrotondamento(self):
        self.assertEqual(completion_rate(2, 3), Decimal("66.67"))
        self.assertEqual(completion_rate(1, 32), Decimal("3.13"))

    def test_vuoto(self):
        self.assertEqual(completion_rate(0, 0), Decimal("0.00"))