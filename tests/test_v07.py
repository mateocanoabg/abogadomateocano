"""Pruebas de la 0.7.0: secretario jurídico, control antes de entregar, resumen de auditoría y minería. Datos inventados."""

import datetime as dt
import os
import tempfile
import unittest

HOY = dt.date(2026, 12, 8)


class TestParteDiario(unittest.TestCase):
    def test_grupos(self):
        from abogadomateocano import secretario
        filas = [
            {"causa": "Pérez c/ Ficticia SA", "vencimiento": "01/12/2026"},
            {"causa": "Gómez c/ Inventada", "vencimiento": "08/12/2026", "tarea": "contestar traslado"},
            {"causa": "Ruiz s/ sucesión", "vencimiento": "10/12/2026"},
            {"causa": "López c/ Nada", "ultimo_movimiento": "01/09/2026"},
            {"causa": "Sin datos"},
            {"causa": "Fecha mala", "vencimiento": "ayer"},
            {"causa": ""},
        ]
        g = secretario.parte_diario(filas, hoy=HOY)
        self.assertEqual([i["causa"] for i in g["vencido"]], ["Pérez c/ Ficticia SA"])
        self.assertEqual([i["causa"] for i in g["hoy"]], ["Gómez c/ Inventada"])
        self.assertEqual([i["causa"] for i in g["pronto"]], ["Ruiz s/ sucesión"])
        self.assertEqual([i["causa"] for i in g["quieto"]], ["López c/ Nada"])
        self.assertEqual(len(g["sin_datos"]), 2)
        texto = secretario.informe_parte(g, HOY)
        self.assertIn("VENCIDOS", texto)
        self.assertIn("contestar traslado", texto)

    def test_word(self):
        from abogadomateocano import secretario
        with tempfile.TemporaryDirectory() as t:
            g = secretario.parte_diario([{"causa": "X", "vencimiento": "01/12/2026"}], hoy=HOY)
            ruta = secretario.parte_docx(g, os.path.join(t, "parte.docx"), HOY)
            self.assertTrue(os.path.getsize(ruta) > 1000)


class TestEscritoYControl(unittest.TestCase):
    def test_escrito_con_huecos_no_sale(self):
        from abogadomateocano import secretario
        with tempfile.TemporaryDirectory() as t:
            ruta, faltan = secretario.escrito_corto(
                "pronto_despacho", {"organo": "Señor Juez", "caratula": "A c/ B", "expediente": "1/2026"},
                os.path.join(t, "e.docx"))
            self.assertIn("fecha_escrito", faltan)
            self.assertIn("compareciente", faltan)
            res = secretario.control_salida(ruta)
            self.assertEqual(res[0][0], "alta")
            self.assertIn("NO SALE", secretario.informe_salida(res))

    def test_escrito_completo_sale(self):
        from abogadomateocano import secretario
        datos = {"organo": "Señor Juez", "caratula": "A c/ B", "expediente": "1/2026",
                 "compareciente": "Ana Ficticia, Abogada", "caracter": "apoderada de A", "matricula": "0000",
                 "fecha_escrito": "01/12/2026", "que_se_presento": "un pedido de embargo"}
        with tempfile.TemporaryDirectory() as t:
            ruta, faltan = secretario.escrito_corto("pronto_despacho", datos, os.path.join(t, "e.docx"))
            self.assertEqual(faltan, [])
            res = secretario.control_salida(ruta, autor_esperado="Dr. Mateo Cano")
            self.assertFalse([h for h in res if h[0] == "alta"], res)

    def test_tipo_desconocido(self):
        from abogadomateocano import secretario
        with self.assertRaises(ValueError):
            secretario.escrito_corto("nada", {}, "x.docx")

    def test_rastro_de_ia_y_autor(self):
        import docx
        from abogadomateocano import secretario
        with tempfile.TemporaryDirectory() as t:
            ruta = os.path.join(t, "a.docx")
            d = docx.Document()
            d.add_paragraph("Como modelo de lenguaje, redacté esto con ChatGPT.")
            d.core_properties.author = "Otra Persona"
            d.save(ruta)
            res = secretario.control_salida(ruta, autor_esperado="Dr. Mateo Cano")
            textos = " ".join(x[1] for x in res)
            self.assertIn("rastro", textos)
            self.assertIn("Otra Persona", textos)

    def test_comentarios_y_cambios(self):
        import shutil
        import zipfile
        import docx
        from abogadomateocano import secretario
        with tempfile.TemporaryDirectory() as t:
            ruta = os.path.join(t, "a.docx")
            docx.Document().save(ruta)
            malo = os.path.join(t, "b.docx")
            with zipfile.ZipFile(ruta) as zi, zipfile.ZipFile(malo, "w") as zo:
                for n in zi.namelist():
                    datos = zi.read(n)
                    if n == "word/document.xml":
                        datos = datos.replace(b"<w:body>", b"<w:body><w:ins w:id=\"1\"><w:r><w:t>x</w:t></w:r></w:ins>")
                    zo.writestr(n, datos)
                zo.writestr("word/comments.xml", "<w:comments xmlns:w='http://schemas.openxmlformats.org/wordprocessingml/2006/main'/>")
            textos = " ".join(x[1] for x in secretario.control_salida(malo))
            self.assertIn("comentarios", textos)
            self.assertIn("cambios sin aceptar", textos)
            shutil.rmtree(t, ignore_errors=True)

    def test_estricto(self):
        import docx
        from abogadomateocano import secretario
        with tempfile.TemporaryDirectory() as t:
            ruta = os.path.join(t, "a.docx")
            d = docx.Document()
            d.add_paragraph("Texto con raya — larga.")
            d.save(ruta)
            self.assertFalse([h for h in secretario.control_salida(ruta) if "rayas" in h[1]])
            self.assertTrue([h for h in secretario.control_salida(ruta, estilo_estricto=True) if "rayas" in h[1]])


class TestResumenYMineria(unittest.TestCase):
    def _auditar(self, textos, tramite):
        from abogadomateocano import auditar
        with tempfile.TemporaryDirectory() as t:
            rutas = []
            for i, x in enumerate(textos):
                r = os.path.join(t, f"d{i}.txt")
                with open(r, "w", encoding="utf-8") as f:
                    f.write(x)
                rutas.append(r)
            return auditar.auditar(rutas, tramite=tramite, anio=2026, usar_ocr=False)

    def test_mina_distinta_y_errata(self):
        h = self._auditar(["Dictamen sobre la MINA “La Esperanza”. Dictamen.", "Resolución: MINA “El Cóndor”."],
                          "mineria_concesion")
        self.assertTrue([x for x in h if x.tipo == "Nombre de mina distinto entre documentos"])
        h = self._auditar(["MINA “La Esperanza I”.", "MINA “La Esperanza 1”."], "mineria_concesion")
        self.assertFalse([x for x in h if x.gravedad == "alta" and "mina" in x.tipo.lower()])

    def test_cateo_grande(self):
        h = self._auditar(["Solicitud de cateo por 12.500 hectáreas. Dictamen favorable."], "mineria_cateo")
        self.assertTrue([x for x in h if x.tipo == "Cateo de más de 10.000 hectáreas"])
        self.assertIn("12.500", [x for x in h if x.tipo == "Cateo de más de 10.000 hectáreas"][0].texto)

    def test_caducidad_sin_intimacion(self):
        h = self._auditar(["Se aconseja la caducidad por falta de pago del canon."], "mineria_caducidad")
        self.assertTrue([x for x in h if x.tipo == "Caducidad por canon sin intimación"])

    def test_tramites_mineria_listados(self):
        from abogadomateocano import auditar
        self.assertIn("mineria_cesion", auditar.tramites())

    def test_resumen_agrupa(self):
        from abogadomateocano import auditar
        H = [auditar.Hallazgo("media", "Falta un documento", f"No encontré {i}") for i in range(5)]
        H.append(auditar.Hallazgo("alta", "CUIT inválido", "x"))
        r = auditar.resumen(H)
        self.assertEqual(len(r), 2)
        self.assertEqual(r[0][0], "CUIT inválido")
        self.assertEqual(r[1][1], 5)
        self.assertIn("2 cosas", auditar.informe_resumen(H))


if __name__ == "__main__":
    unittest.main()
