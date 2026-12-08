"""Pruebas de la 0.6.0: leyes y decretos, auditoría de expedientes, juicios y bot en equipo. Datos inventados."""

import datetime as dt
import os
import tempfile
import unittest

VIGENTE = """LEY DE PRUEBA
EL SENADO SANCIONA CON FUERZA DE LEY:
ARTÍCULO 1°.- Créase el Registro Ficticio de Prestadores.
ARTÍCULO 2°.- La inscripción vence a los 30 días.
ARTÍCULO 3°.- Lo dispuesto en el artículo 9° se aplica y/o se reglamentará.
ARTÍCULO 4°.- Derógase toda norma que se oponga a la presente.
ARTÍCULO 5°.- Comuníquese al Poder Ejecutivo."""

MODIFICATORIA = """ARTÍCULO 1°.- Sustitúyese el artículo 2° de la Ley 9999, el que quedará redactado de la siguiente manera:
“ARTÍCULO 2°.- La inscripción vence a los treinta (30) días hábiles.”
ARTÍCULO 2°.- Incorpórase como artículo 2° bis de la Ley 9999 el siguiente:
“ARTÍCULO 2° bis.- La autoridad de aplicación es el Ministerio Ficticio.”
ARTÍCULO 3°.- Derógase el artículo 4° de la Ley 9999.
ARTÍCULO 4°.- Comuníquese al Poder Ejecutivo."""


class TestLegislar(unittest.TestCase):
    def test_texto_ordenado(self):
        from abogadomateocano import legislar as L
        enc, arts, notas, av = L.aplicar_modificaciones(VIGENTE, MODIFICATORIA, "la Ley 10000")
        d = dict(arts)
        self.assertEqual(list(d), ["1", "2", "2 bis", "3", "4", "5"])  # no confunde la Ley 9999 con un artículo
        self.assertIn("treinta (30) días hábiles", d["2"])
        self.assertEqual(d["4"], "(Derogado.)")
        self.assertIn("art. 1 de la Ley 10000", notas["2"])
        self.assertEqual(av, [])

    def test_cuadro_comparativo(self):
        from abogadomateocano import legislar as L
        enc, arts, _, _ = L.aplicar_modificaciones(VIGENTE, MODIFICATORIA)
        estados = {k: e for k, _, _, e in L.cuadro(VIGENTE, L.texto_plano(enc, arts))}
        self.assertEqual(estados["2"], "modificado")
        self.assertEqual(estados["2 bis"], "nuevo")
        self.assertEqual(estados["1"], "sin cambios")
        with tempfile.TemporaryDirectory() as t:
            ruta = L.cuadro_docx(L.cuadro(VIGENTE, L.texto_plano(enc, arts)), os.path.join(t, "c.docx"))
            from docx import Document
            self.assertEqual(Document(ruta).core_properties.author, "Dr. Mateo Cano")

    def test_control_tecnica(self):
        from abogadomateocano import legislar as L
        textos = " | ".join(t for _, _, t, _ in L.controlar_norma(VIGENTE))
        for esperado in ("artículo 9", "autoridad de aplicación", "Derogación genérica", "y/o",
                         "hábiles o corridos", "reglamentar sin plazo", "No dice desde cuándo rige"):
            self.assertIn(esperado, textos)

    def test_proyecto_decreto_y_control(self):
        from abogadomateocano import legislar as L
        with tempfile.TemporaryDirectory() as t:
            ruta = L.proyecto_docx("decreto", {"visto": "El expediente de prueba", "considerandos": "es necesario",
                                               "norma_competencia": "la Constitución", "autoridad": "El Gobernador",
                                               "articulado": "Apruébase el reglamento."}, os.path.join(t, "p.docx"))
            texto = L.leer_texto(ruta)
        self.assertIn("ARTÍCULO 2°.- Comuníquese", texto)
        self.assertIn("Que es necesario", texto)
        self.assertEqual([a for a in L.controlar_norma(texto) if a[1] == "alta"], [])

    def test_remision_a_otra_ley_no_es_error(self):
        from abogadomateocano import legislar as L
        t = "ARTÍCULO 1°.- Aplícase el artículo 45 de la Ley 9999.\nARTÍCULO 2°.- Comuníquese."
        self.assertFalse(any("no existe" in x[2] for x in L.controlar_norma(t)))


class TestAuditar(unittest.TestCase):
    def test_cruces(self):
        from abogadomateocano import auditar
        with tempfile.TemporaryDirectory() as t:
            a, b = os.path.join(t, "acta.txt"), os.path.join(t, "constancia.txt")
            with open(a, "w", encoding="utf-8") as f:
                f.write("Catamarca, 10 de julio de 2025. Oferente GOMEZ SRL CUIT 30-71234567-9 por la suma total de "
                        "$ 1.500.000,00. Art. 98 inc. a) de la Ley 9999 y art. 98 inc. e) de la Ley 9999. "
                        "CONTRATACIÒN. Adjudícase y fíjase el día de apertura.")
            with open(b, "w", encoding="utf-8") as f:
                f.write("Constancia de inscripción CUIT 30-71234567-3. Monto total de $ 1.500.000.000,00. 18/07/2026")
            h = auditar.auditar([a, b], tramite="contratacion_directa", anio=2026)
            tipos = {x.tipo for x in h}
            for esperado in ("CUIT distinto entre documentos", "Monto con ceros de más o de menos",
                             "Mismo artículo con incisos distintos", "Llamado y adjudicación mezclados",
                             "Tilde invertida", "Personería sin acreditar", "Año del año anterior", "Falta un documento"):
                self.assertIn(esperado, tipos)
            csv_ = auditar.guardar_csv(h, os.path.join(t, "h.csv"))
            self.assertTrue(os.path.getsize(csv_) > 0)

    def test_tramite_desconocido(self):
        from abogadomateocano import auditar
        with tempfile.TemporaryDirectory() as t:
            a = os.path.join(t, "x.txt")
            open(a, "w").write("nada")
            with self.assertRaises(ValueError):
                auditar.auditar([a], tramite="no_existe")

    def test_celda_csv(self):
        from abogadomateocano.textos import celda_csv
        self.assertEqual(celda_csv("=HYPERLINK(1)"), "'=HYPERLINK(1)")
        self.assertEqual(celda_csv("hola"), "hola")


class TestCausas(unittest.TestCase):
    def test_caducidad_con_feria(self):
        from abogadomateocano import causas
        v = causas.vence_caducidad(dt.date(2026, 10, 15), 6, [(dt.date(2027, 1, 1), dt.date(2027, 1, 31))])
        self.assertEqual(v, dt.date(2027, 5, 16))  # 15/04/2027 + 31 días de feria
        t = causas.tablero_caducidad([{"causa": "A c/ B", "fuero": "primera", "ultimo_impulso": "10/05/2026"},
                                      {"causa": "C c/ D", "fuero": "segunda", "ultimo_impulso": "01/12/2026"}],
                                     hoy=dt.date(2026, 12, 8))
        self.assertEqual(t[0]["causa"], "A c/ B")
        self.assertTrue(t[0]["estado"].startswith("VENCIDA"))

    def test_astreintes_y_regimen(self):
        from abogadomateocano import causas
        r = causas.astreintes("$ 1.000", "01/12/2026", "10/12/2026", tope=5000)
        self.assertEqual(r["dias"], 10)
        self.assertEqual(r["total"], 5000)
        self.assertIn("Ley 340", causas.regimen("01/01/2015", "fondo"))
        self.assertIn("Ley 26.994", causas.regimen("01/08/2015", "fondo"))

    def test_recurso(self):
        from abogadomateocano import causas
        res = causas.revisar_recurso("Recurso contra la sentencia definitiva. Agravio.", "casacion")
        self.assertTrue(any(ok is False for ok, _, _ in res))
        self.assertIn("Lista de control", causas.informe_recurso(res))


class TestBotEquipo(unittest.TestCase):
    def setUp(self):
        from abogadomateocano import bot
        self.tmp = tempfile.TemporaryDirectory()
        self._uso = bot.USO
        bot.USO = os.path.join(self.tmp.name, "uso.csv")
        self.enviados = []
        env = self.enviados

        class B(bot.Bot):
            def decir(self, t, chat=None, botones=None):
                env.append((str(chat or self.chat), t, botones))

            def _api(self, m, d=None, timeout=40):
                return {}

        self.b = B(token="x", chat="1", equipo=bot.leer_equipo("2:Ana:colega,3:Juan:lector,xx:mal"))

    def tearDown(self):
        from abogadomateocano import bot
        bot.USO = self._uso
        self.tmp.cleanup()

    def _msg(self, uid, texto, chat=None, tipo="private"):
        return {"message": {"chat": {"id": int(chat or uid), "type": tipo}, "from": {"id": int(uid)}, "text": texto}}

    def test_equipo_leido(self):
        self.assertEqual(self.b.equipo, {"2": ("Ana", "colega"), "3": ("Juan", "lector")})

    def test_extrano_ignorado_y_grupo_ignorado(self):
        self.b._atender(self._msg(9, "/plazo 04/12/2026 3"))
        self.b._atender(self._msg(2, "/plazo 04/12/2026 3", chat=-55, tipo="group"))
        self.assertEqual(self.enviados, [])

    def test_menu_con_botones_y_espejo(self):
        self.b._atender(self._msg(2, "hola"))
        self.assertIsNotNone(self.enviados[-1][2])  # menú con botones
        self.b._atender({"callback_query": {"id": "q", "data": "plazo", "from": {"id": 2},
                                            "message": {"chat": {"id": 2, "type": "private"}}}})
        self.b._atender(self._msg(2, "04/12/2026 3"))
        self.assertIn("VENCE", self.enviados[-1][1])
        self.assertTrue(any(c == "1" and "[Ana] usó: /plazo" in t for c, t, _ in self.enviados))  # espejo al dueño

    def test_permisos(self):
        self.b._atender(self._msg(3, "/tapar a@b.com"))
        self.assertIn("no está habilitada", self.enviados[-1][1])
        self.b._atender(self._msg(2, "/uso"))
        self.assertIn("no está habilitada", self.enviados[-1][1])
        self.b._atender(self._msg(1, "/uso"))
        self.assertIn("Juan", self.enviados[-1][1])

    def test_aviso_de_espejo_al_entrar(self):
        self.b._atender(self._msg(3, "/start"))
        self.assertIn("ve un resumen", self.enviados[-1][1])

    def test_nombre_de_archivo_seguro(self):
        from abogadomateocano.bot import _nombre_seguro
        self.assertEqual(_nombre_seguro("a:b?.pdf"), "a_b_.pdf")
        self.assertTrue(_nombre_seguro("CON.txt").startswith("_"))


class TestPanelNuevo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import threading
        from http.server import ThreadingHTTPServer
        from abogadomateocano import panel
        cls.panel = panel
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), panel.Manejador)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.srv.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def _post(self, ruta, campos):
        import json
        import urllib.request
        req = urllib.request.Request(self.url + ruta, data=json.dumps(campos).encode(), method="POST",
                                     headers={"X-BC": self.panel.TOKEN, "Content-Type": "application/json"})
        with urllib.request.urlopen(req) as r:
            return json.loads(r.read())

    def test_norma_y_juicios(self):
        r = self._post("/api/norma", {"accion": "controlar", "texto": VIGENTE})
        self.assertIn("Observaciones.docx", r["generados"])
        r = self._post("/api/juicios", {"accion": "astreintes", "monto": "100", "desde": "01/12/2026", "hasta": "02/12/2026"})
        self.assertIn("2 días", r["texto"])
        r = self._post("/api/norma", {"accion": "proyecto", "tipo": "ley", "articulado": "Créase el registro."})
        self.assertIn("Proyecto de ley.docx", r["generados"])


if __name__ == "__main__":
    unittest.main()


class TestMcpSensibles(unittest.TestCase):
    def test_no_entrega_env_ni_tabla(self):
        from abogadomateocano import mcp_servidor
        for nombre in (".env", "x_TABLA_PRIVADA_no_compartir.csv", "uso_bot.csv"):
            with self.assertRaises(PermissionError):
                mcp_servidor.ruta_segura(os.path.join(mcp_servidor.BASE, nombre))
