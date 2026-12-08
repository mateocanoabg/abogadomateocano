import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from abogadomateocano import conectar  # noqa: E402


class TestConectar(unittest.TestCase):
    def test_suma_sin_pisar_lo_otro(self):
        with tempfile.TemporaryDirectory() as d:
            ruta = os.path.join(d, "sub", "config.json")
            self.assertEqual(conectar.sumar(ruta), "")
            os.makedirs(os.path.dirname(ruta), exist_ok=True)
            with open(ruta, "w", encoding="utf-8") as f:
                json.dump({"mcpServers": {"otro": {"command": "x"}}, "tema": "oscuro"}, f)
            copia = conectar.sumar(ruta)
            self.assertTrue(os.path.isfile(copia))
            datos = json.load(open(ruta, encoding="utf-8"))
            self.assertIn("otro", datos["mcpServers"])
            self.assertEqual(datos["mcpServers"]["abogadomateocano"]["args"][-1], "mcp")
            self.assertEqual(datos["tema"], "oscuro")

    def test_no_toca_un_archivo_roto(self):
        with tempfile.TemporaryDirectory() as d:
            ruta = os.path.join(d, "c.json")
            open(ruta, "w").write("{no es json")
            with self.assertRaises(ValueError):
                conectar.sumar(ruta)
            self.assertEqual(open(ruta).read(), "{no es json")

    def test_texto(self):
        t = conectar.texto()
        self.assertIn("mcpServers", t)
        self.assertIn("ChatGPT", t)


if __name__ == "__main__":
    unittest.main()
