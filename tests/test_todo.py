"""Pruebas. Correr con:  python -m unittest discover -s tests"""

import datetime as dt
import os
import sys
import tempfile
import unittest

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, RAIZ)

from abogadomateocano.recetas import NO_RECETAS  # noqa: E402
from abogadomateocano import armar, bitacora, contratos, ensenar, pases, patrones, textos, validar  # noqa: E402

EJ = os.path.join(RAIZ, "ejemplos")


class TestValidar(unittest.TestCase):
    def test_cuit(self):
        self.assertTrue(validar.cuit_valido("30-71234567-1"))
        self.assertTrue(validar.cuit_valido("20123456786"))
        self.assertFalse(validar.cuit_valido("30-71234567-2"))
        self.assertFalse(validar.cuit_valido("123"))

    def test_expediente(self):
        self.assertTrue(validar.expediente_valido("EX-2026-00001234- -PRV-EJEMPLO"))
        self.assertFalse(validar.expediente_valido("expediente 1234"))

    def test_monto_letras_no_coincide(self):
        texto = "por la suma de PESOS DOS MIL CON 00/100 ($ 3.000,00)"
        self.assertTrue(any("Monto" in a for a in validar.revisar_texto(texto)))

    def test_monto_letras_coincide(self):
        texto = "por la suma de PESOS UN MILLÓN QUINIENTOS MIL CON 00/100 ($ 1.500.000,00)"
        self.assertFalse(any("Monto" in a for a in validar.revisar_texto(texto)))

    def test_huecos(self):
        self.assertTrue(any("hueco" in a for a in validar.revisar_texto("CUIT ..........")))
        self.assertTrue(any("hueco" in a for a in validar.revisar_texto("Plazo {{ plazo }}")))

    def test_fecha_imposible(self):
        self.assertTrue(any("imposible" in a for a in validar.revisar_texto("el 31/02/2026")))


class TestTextos(unittest.TestCase):
    def test_monto(self):
        self.assertEqual(textos.monto_a_numero("$ 1.234.567,89"), 1234567.89)
        self.assertEqual(textos.formatear_monto(1500), "$ 1.500,00")
        self.assertEqual(textos.monto_en_letras(1001.5), "PESOS UN MIL UN CON 50/100")

    def test_tildes(self):
        nuevo, cambios = textos.corregir_acentos("La Resolucion del tramite y la imputacion")
        self.assertIn("Resolución", nuevo)
        self.assertIn("imputación", nuevo)
        self.assertIn("tramite", nuevo)  # puede ser verbo: no se toca

    def test_fechas(self):
        self.assertEqual(textos.leer_fecha("07/12/2026"), dt.date(2026, 12, 7))
        self.assertEqual(textos.leer_fecha("7 de diciembre de 2026"), dt.date(2026, 12, 7))


class TestPatrones(unittest.TestCase):
    def test_buscar(self):
        t = "CUIT 30-71234567-1, DNI: 12.345.678, monto $ 1.500,00 y EX-2026-00001234- -PRV-EJEMPLO"
        self.assertEqual(patrones.buscar("cuit", t), "30-71234567-1")
        self.assertEqual(patrones.buscar("dni", t), "12.345.678")
        self.assertEqual(patrones.buscar("monto", t), "$ 1.500,00")
        self.assertEqual(patrones.buscar("expediente_gde", t), "EX-2026-00001234- -PRV-EJEMPLO")


class TestArmar(unittest.TestCase):
    def test_resolucion_y_dictamen(self):
        import yaml
        with open(os.path.join(EJ, "datos_ficticios.yaml"), encoding="utf-8") as f:
            datos = yaml.safe_load(f)
        with tempfile.TemporaryDirectory() as tmp:
            res = armar.armar(os.path.join(RAIZ, "recetas", "resolucion_y_dictamen.yaml"),
                              [os.path.join(EJ, "expediente_ficticio.txt")], datos, tmp)
            self.assertEqual(len(res["generados"]), 2)
            self.assertEqual(res["valores"]["cuit"], "30-71234567-1")
            self.assertEqual(len(res["valores"]["antecedentes"]), 4)
            import docx
            texto = "\n".join(p.text for p in docx.Document(res["generados"][0]).paragraphs)
            self.assertIn("PESOS UN MILLÓN QUINIENTOS MIL", texto)
            self.assertNotIn("{{", texto)
            self.assertTrue(os.path.exists(res["informe"]))

    def test_todas_las_recetas_arman(self):
        carpeta = os.path.join(RAIZ, "recetas")
        for nombre in os.listdir(carpeta):
            if not nombre.endswith(".yaml") or nombre in NO_RECETAS:
                continue
            with tempfile.TemporaryDirectory() as tmp:
                res = armar.armar(os.path.join(carpeta, nombre),
                                  [os.path.join(EJ, "expediente_ficticio.txt")], {}, tmp)
                self.assertTrue(res["generados"], nombre)

    def test_contrato_modelo_pasa_el_control(self):
        """El contrato que arma la herramienta tiene que pasar su propio control."""
        datos = {k: "dato de prueba" for k in (
            "organismo", "autoridad", "cargo_autoridad", "norma_competencia", "domicilio",
            "objeto", "tareas", "plazo", "forma_pago", "imputacion", "jurisdiccion", "lugar")}
        datos.update({"fecha_inicio": "01/01/2027", "fecha_fin": "30/06/2027"})
        with tempfile.TemporaryDirectory() as tmp:
            res = armar.armar(os.path.join(RAIZ, "recetas", "contrato_locacion_servicios.yaml"),
                              [os.path.join(EJ, "expediente_ficticio.txt")], datos, tmp)
            import docx
            texto = "\n".join(p.text for p in docx.Document(res["generados"][0]).paragraphs)
            r = contratos.revisar_contrato(texto, "locacion_servicios")
            self.assertEqual(r["faltan"], [], r["faltan"])
            self.assertEqual(r["alertas_rojas"], [], r["alertas_rojas"])


class TestContratos(unittest.TestCase):
    def test_contrato_flojo(self):
        r = contratos.revisar_contrato("Contrato. Objeto: sonido. Precio a convenir.", "general")
        self.assertIn("Plazo o vigencia con fecha de inicio y de fin", r["faltan"])
        self.assertTrue(any("indeterminados" in a for a in r["alertas_rojas"]))


class TestBitacora(unittest.TestCase):
    def test_entradas_y_salidas(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = os.path.join(tmp, "b.db")
            with open(os.path.join(EJ, "bandeja_ficticia_dia1.txt"), encoding="utf-8") as f:
                r1 = bitacora.registrar_bandeja(f.read(), db, fecha=dt.datetime(2026, 12, 1))
            self.assertEqual(len(r1["entraron"]), 2)
            with open(os.path.join(EJ, "bandeja_ficticia_dia2.txt"), encoding="utf-8") as f:
                r2 = bitacora.registrar_bandeja(f.read(), db, fecha=dt.datetime(2026, 12, 5))
            self.assertEqual(r2["entraron"], ["EX-2026-00009999- -PRV-EJEMPLO"])
            self.assertEqual(r2["salieron"], ["EX-2026-00001234- -PRV-EJEMPLO"])
            inf = bitacora.informe(db, dias_alerta=5, hoy=dt.datetime(2026, 12, 8))
            demorados = [f["expediente"] for f in inf if f["demorado"]]
            self.assertEqual(demorados, ["EX-2026-00005678- -PRV-EJEMPLO"])


class TestEnsenarYPases(unittest.TestCase):
    def test_ensenar(self):
        import docx
        with tempfile.TemporaryDirectory() as tmp:
            viejo = os.path.join(tmp, "viejo.docx")
            d = docx.Document()
            d.add_paragraph("Apruébase el contrato con JUAN FICTICIO por $ 10.000,00.")
            d.save(viejo)
            nueva = os.path.join(tmp, "nueva.docx")
            conteo = ensenar.plantilla_desde_documento(
                viejo, nueva, {"JUAN FICTICIO": "interesado", "$ 10.000,00": "monto"})
            self.assertEqual(conteo, {"interesado": 1, "monto": 1})
            campos, _ = ensenar.campos_de_plantilla(nueva)
            self.assertEqual(campos, ["interesado", "monto"])
            receta = ensenar.receta_desde_plantilla(nueva, os.path.join(tmp, "r.yaml"), "Prueba")
            self.assertEqual(receta["campos"]["monto"]["buscar"], "monto")

    def test_pase(self):
        texto = pases.armar_pase("devolucion_por_faltantes", {"area": "Compras"})
        self.assertIn("Compras", texto)
        self.assertIn("[COMPLETAR: faltantes]", texto)


if __name__ == "__main__":
    unittest.main()
