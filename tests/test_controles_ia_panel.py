"""Pruebas de controles de coherencia, IA (sin conexión real) y panel web."""

import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from unittest import mock

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, RAIZ)

from abogadomateocano import avisos, ia, panel, validar  # noqa: E402

CBU_FICTICIO = "0110000612345678901233"


class TestCoherencia(unittest.TestCase):
    def alertas(self, texto):
        return " | ".join(validar.revisar_coherencia(texto))

    def test_dia_semana(self):
        self.assertIn("cae lunes", self.alertas("el martes 7 de diciembre de 2026 a las 21 hs"))
        self.assertNotIn("cae", self.alertas("el lunes 7 de diciembre de 2026"))

    def test_medianoche(self):
        self.assertIn("medianoche", self.alertas("Actúa a las 01:30 hs en el escenario"))
        self.assertNotIn("medianoche", self.alertas("a las 01:30 hs del día siguiente"))

    def test_cbu(self):
        self.assertTrue(validar.cbu_valido(CBU_FICTICIO))
        self.assertFalse(validar.cbu_valido(CBU_FICTICIO[:-1] + "4"))

    def test_denominaciones_y_naturaleza(self):
        a = self.alertas("El adjudicatario deberá... el concesionario abonará... en este comodato y locación")
        self.assertIn("varios nombres", a)
        self.assertIn("Mezcla de figuras", a)

    def test_remision_y_anexos(self):
        texto = "CLÁUSULA 1: objeto.\nCLÁUSULA 2: plazo.\nSegún la cláusula 7 y el Anexo II."
        a = self.alertas(texto)
        self.assertIn("cláusula 7", a)
        self.assertIn("anexos", a)

    def test_cuotas(self):
        a = self.alertas("Total $ 100.000,00 pagadero en 3 cuotas mensuales de $ 30.000,00")
        self.assertIn("cuotas", a)
        self.assertNotIn("cuotas", self.alertas("Total $ 90.000,00 en 3 cuotas de $ 30.000,00"))

    def test_anios(self):
        self.assertIn("años distintos", self.alertas("Edición 2025 ... evento 2026"))

    def test_citas(self):
        a = self.alertas("Constancia de AFIP y Código Civil art. 1197")
        self.assertIn("ARCA", a)
        self.assertIn("Código Civil y Comercial", a)


class TestIA(unittest.TestCase):
    def test_anonimizar_y_restaurar(self):
        t = "CUIT 30-71234567-1, DNI 12.345.678, correo a@b.com, EX-2026-00001234- -PRV-EJEMPLO"
        tapado, tabla = ia.anonimizar(t)
        for dato in ("30-71234567-1", "12.345.678", "a@b.com", "EX-2026-00001234"):
            self.assertNotIn(dato, tapado)
        self.assertEqual(ia.restaurar(tapado, tabla), t)

    def test_sin_ia_configurada(self):
        with mock.patch.dict(os.environ, {"AMC_IA_PROVEEDOR": "ninguno"}):
            self.assertFalse(ia.activa())

    def test_extraer_campos_compatible_openai(self):
        respuesta = {"choices": [{"message": {"content": '{"cuit": "[CUIT_1]", "objeto": null}'}}]}
        enviados = []

        class R:
            def __init__(self, req):
                enviados.append(json.loads(req.data))

            def read(self):
                return json.dumps(respuesta).encode()

            def __enter__(self):
                return self

            def __exit__(self, *a):
                pass

        conf = {"proveedor": "openrouter", "clave": "x", "modelo": "m", "url": "https://x/y",
                "anonimizar": True, "max_caracteres": 1000}
        with mock.patch("urllib.request.urlopen", lambda req, timeout=0: R(req)):
            datos = ia.extraer_campos("CUIT 30-71234567-1", {"cuit": "CUIT", "objeto": "objeto"}, conf)
        self.assertEqual(datos, {"cuit": "30-71234567-1", "objeto": None})
        self.assertNotIn("30-71234567-1", json.dumps(enviados))  # no salió el dato real


class TestAvisos(unittest.TestCase):
    def test_texto(self):
        filas = [{"expediente": "EX-1", "dias": 9, "demorado": True},
                 {"expediente": "EX-2", "dias": 1, "demorado": False}]
        self.assertIn("1 para mirar de 2", avisos.texto_demorados(filas))


class TestPanel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from http.server import ThreadingHTTPServer

        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), panel.Manejador)
        cls.url = f"http://127.0.0.1:{cls.srv.server_address[1]}"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def _post(self, ruta, campos, archivos=(), cabecera=True):
        limite = "----bc"
        partes = []
        for k, v in campos.items():
            partes.append(f'--{limite}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        for nombre, contenido in archivos:
            partes.append(f'--{limite}\r\nContent-Disposition: form-data; name="archivos"; '
                          f'filename="{nombre}"\r\nContent-Type: text/plain\r\n\r\n'.encode() + contenido + b"\r\n")
        cuerpo = b"".join(partes) + f"--{limite}--\r\n".encode()
        req = urllib.request.Request(self.url + ruta, data=cuerpo, method="POST",
                                     headers={"Content-Type": f"multipart/form-data; boundary={limite}",
                                              **({"X-BC": panel.TOKEN} if cabecera else {})})
        with urllib.request.urlopen(req) as r:
            return json.loads(r.read())

    def test_chat(self):
        with urllib.request.urlopen(self.url + "/chat?t=" + panel.TOKEN) as r:
            h = r.read().decode()
        self.assertIn("Asistente abogadomateocano", h)
        self.assertNotIn("<!--EJ-->", h)
        with self.assertRaises(urllib.error.HTTPError):
            urllib.request.urlopen(self.url + "/chat")
        self.assertIn("VENCE", self._post("/api/chat", {"accion": "plazo", "fecha": "04/12/2026", "dias": "10"})["texto"])
        self.assertIn("error", self._post("/api/chat", {"accion": "plazo", "fecha": "xx", "dias": "10"}))
        self.assertEqual(len(self._post("/api/chat", {"accion": "dato", "valor": "30-71234567-2 20123456789"})["lineas"]), 2)
        self.assertIn("alertas", self._post("/api/chat", {"accion": "revisar", "texto": "CUIT 30-11111111-1"}))
        self.assertIn("texto", self._post("/api/chat", {"accion": "tapar", "texto": "DNI 12.345.678"}))
        r = self._post("/api/chat", {"accion": "leer"}, [("a.txt", "Hola mundo".encode())])
        self.assertIn("Hola mundo", r["texto"])
        with self.assertRaises(urllib.error.HTTPError):
            self._post("/api/chat", {"accion": "plazo"}, cabecera=False)

    def test_pagina_y_estado(self):
        with urllib.request.urlopen(self.url + "/?t=" + panel.TOKEN) as r:
            self.assertIn("Dr. Mateo Cano", r.read().decode())
        with self.assertRaises(urllib.error.HTTPError):
            urllib.request.urlopen(self.url + "/api/estado")  # sin la clave de la sesión: no
        req = urllib.request.Request(self.url + "/api/estado", headers={"X-BC": panel.TOKEN})
        with urllib.request.urlopen(req) as r:
            est = json.loads(r.read())
        self.assertIn("contratacion_directa", est["tramites"])
        self.assertTrue(any(x["id"].endswith("resolucion_y_dictamen.yaml") for x in est["recetas"]))
        self.assertIn("locacion_servicios", est["contratos"])

    def test_post_sin_cabecera_rechazado(self):
        with self.assertRaises(urllib.error.HTTPError):
            self._post("/api/pase", {"clave": "archivo"}, cabecera=False)

    def test_armar_y_descargar(self):
        with open(os.path.join(RAIZ, "ejemplos", "expediente_ficticio.txt"), "rb") as f:
            contenido = f.read()
        r = self._post("/api/armar", {"receta": "recetas/resolucion_y_dictamen.yaml", "datos": "{}"},
                       [("expediente.txt", contenido)])
        self.assertIn("CONTROL.txt", r["generados"])
        self.assertEqual(r["valores"]["cuit"], "30-71234567-1")
        nombre = urllib.parse.quote(r["generados"][0])
        with self.assertRaises(urllib.error.HTTPError):
            urllib.request.urlopen(f"{self.url}/descargar/{r['trabajo']}/{nombre}")  # sin clave: no
        with urllib.request.urlopen(f"{self.url}/descargar/{r['trabajo']}/{nombre}?t={panel.TOKEN}") as d:
            self.assertTrue(d.read().startswith(b"PK"))

    def test_descarga_fuera_de_carpeta(self):
        with self.assertRaises(urllib.error.HTTPError):
            urllib.request.urlopen(self.url + "/descargar/000000000000/..%2F..%2Fsecreto.txt")

    def test_token_falso_rechazado(self):
        req = urllib.request.Request(self.url + "/api/pase", data=b"{}", method="POST", headers={"X-BC": "1"})
        with self.assertRaises(urllib.error.HTTPError):
            urllib.request.urlopen(req)

    def test_receta_fuera_de_carpeta(self):
        with self.assertRaises(urllib.error.HTTPError) as e:
            self._post("/api/armar", {"receta": "../../etc/passwd", "datos": "{}"})
        self.assertEqual(e.exception.code, 400)
        self.assertIn("error", json.loads(e.exception.read()))

    def test_revisar_contrato(self):
        r = self._post("/api/revisar", {"tipo": "general"}, [("c.txt", b"Contrato. Precio a convenir.")])
        self.assertTrue(r["resultados"][0]["contrato"]["faltan"])


if __name__ == "__main__":
    unittest.main()


class TestDocumentos(unittest.TestCase):
    def test_comparar_y_limpiar(self):
        import tempfile

        import docx

        from abogadomateocano import documentos
        with tempfile.TemporaryDirectory() as tmp:
            a, b = os.path.join(tmp, "a.docx"), os.path.join(tmp, "b.docx")
            for ruta, precio in ((a, "$ 100,00"), (b, "$ 900,00")):
                d = docx.Document()
                d.add_paragraph("CLÁUSULA 1: objeto.")
                d.add_paragraph(f"CLÁUSULA 2: precio {precio}.")
                d.core_properties.author = "Persona Ficticia"
                d.save(ruta)
            cambios = documentos.comparar(a, b)
            self.assertEqual(len(cambios), 1)
            self.assertIn("<ins>", documentos.informe_html(a, b, cambios))
            limpio = documentos.limpiar(a, os.path.join(tmp, "l.docx"), "Dr. Ejemplo")
            self.assertEqual(docx.Document(limpio).core_properties.author, "Dr. Ejemplo")
