import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from abogadomateocano import validar


class HuecoCompleto(unittest.TestCase):
    def test_no_corta_el_hueco_corto(self):
        t = "Firma [COMPLETAR: Norma que da competencia a quien firma] hoy"
        self.assertTrue(any("quien firma]" in a for a in validar.revisar_texto(t)))


if __name__ == "__main__":
    unittest.main()
