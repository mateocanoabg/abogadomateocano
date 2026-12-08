"""Pruebas de la 0.8.0: catálogo de fuentes públicas, libros gratis, OAI y servicios. Sin internet (respuestas inventadas)."""

import json
import os
import unittest

from abogadomateocano import FIRMA, fuentes

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class TestCatalogo(unittest.TestCase):
    def setUp(self):
        self.lista = fuentes.cargar()

    def test_sin_problemas(self):
        self.assertEqual(fuentes.problemas(self.lista), [])
        self.assertGreater(len(self.lista), 150)

    def test_nada_de_pirateria(self):
        prohibidos = ("libgen", "piratebay", "z-lib", "zlibrary", "annas-archive", "sci-hub", "1lib", "pdfdrive")
        for f in self.lista:
            texto = (f["url"] + f["nombre"]).lower()
            self.assertFalse(any(p in texto for p in prohibidos), f["id"])

    def test_todas_las_provincias_tienen_boletin(self):
        provincias = {"Buenos Aires", "CABA", "Catamarca", "Chaco", "Chubut", "Córdoba", "Corrientes", "Entre Ríos",
                      "Formosa", "Jujuy", "La Pampa", "La Rioja", "Mendoza", "Misiones", "Neuquén", "Río Negro", "Salta",
                      "San Juan", "San Luis", "Santa Cruz", "Santa Fe", "Santiago del Estero", "Tierra del Fuego", "Tucumán"}
        con_boletin = {f["jurisdiccion"] for f in self.lista if f["categoria"] == "boletin"}
        self.assertTrue(provincias <= con_boletin, provincias - con_boletin)

    def test_buscar_sin_acentos_y_con_filtros(self):
        r = fuentes.buscar("cordoba boletin", lista=self.lista)
        self.assertIn("bo_cordoba", [f["id"] for f in r])
        r = fuentes.buscar("", categoria="programa", lista=self.lista)
        self.assertTrue(r and all(f["categoria"] == "programa" for f in r))
        r = fuentes.buscar("", jurisdiccion="neuquen", categoria="jurisprudencia", lista=self.lista)
        self.assertEqual([f["id"] for f in r], ["juris_neuquen"])
        self.assertIn(FIRMA, fuentes.informe(r))
        self.assertIn("No encontré", fuentes.informe([]))

    def test_no_se_automatiza_lo_que_tiene_captcha(self):
        for i in ("pjn_consulta", "ssn", "tad_nacion"):
            self.assertEqual(next(f for f in self.lista if f["id"] == i)["automatizar"], "no")

    def test_markdown_al_dia(self):
        with open(os.path.join(RAIZ, "docs", "FUENTES_PUBLICAS.md"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), fuentes.a_markdown(self.lista),
                             "Rehacer con: python -m abogadomateocano fuentes --markdown")

    def test_problemas_detecta_errores(self):
        malo = [fuentes._normalizar({"id": "x", "categoria": "rara", "estado": "verificado", "url": "ftp://a", "automatizar": True}),
                fuentes._normalizar({"id": "x", "categoria": "boletin", "estado": "probado", "url": "", "automatizar": "si"})]
        errores = " ".join(fuentes.problemas(malo))
        for frase in ("categoría desconocida", "https://", "repetido", "sin dirección", "falta la fecha"):
            self.assertIn(frase, errores)


class TestRed(unittest.TestCase):
    def test_libros(self):
        cuerpo = json.dumps({"docs": [
            {"key": "/works/OL1W", "title": "Bases", "author_name": ["Juan Bautista Alberdi"], "first_publish_year": 1852,
             "ebook_access": "public", "ia": ["basesypuntosdepa00albe"]},
            {"key": "/works/OL2W", "title": "Libro moderno", "ebook_access": "no_ebook"}]}).encode()
        pedidos = []
        lista = fuentes.libros("alberdi bases", abrir=lambda u: (pedidos.append(u), (200, cuerpo))[1])
        self.assertTrue(pedidos[0].startswith("https://openlibrary.org/search.json?"))
        self.assertEqual(lista[0]["leer"], "https://archive.org/details/basesypuntosdepa00albe")
        self.assertEqual(lista[1]["acceso"], "solo ficha")
        self.assertIn("lectura libre", fuentes.informe_libros(lista))
        self.assertEqual(fuentes.libros("  "), [])

    def test_oai_con_token_y_filtro(self):
        def pagina(titulo, token):
            t = f'<resumptionToken>{token}</resumptionToken>' if token else '<resumptionToken/>'
            return (200, f'''<?xml version="1.0"?>
<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><ListRecords>
<record><metadata><oai_dc:dc xmlns:oai_dc="http://www.openarchives.org/OAI/2.0/oai_dc/" xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:title>{titulo}</dc:title><dc:creator>Autora Inventada</dc:creator><dc:date>2024-05-01</dc:date>
<dc:identifier>https://repositorio.ejemplo/handle/1</dc:identifier><dc:subject>Derecho civil</dc:subject>
</oai_dc:dc></metadata></record>{t}</ListRecords></OAI-PMH>'''.encode())
        respuestas = [pagina("La usucapión en el Código Civil", "abc"), pagina("Otro tema", None)]
        pedidos = []

        def abrir(url):
            pedidos.append(url)
            return respuestas.pop(0)
        r = fuentes.oai("https://repositorio.ejemplo/oai/request", "usucapion", pausa=0, abrir=abrir)
        self.assertEqual(len(r), 1)
        self.assertEqual(r[0]["enlaces"], ["https://repositorio.ejemplo/handle/1"])
        self.assertIn("resumptionToken=abc", pedidos[1])
        self.assertIn("2024", fuentes.informe_oai(r))

    def test_oai_id_inexistente(self):
        with self.assertRaises(ValueError):
            fuentes.oai("no_existe", "x", abrir=lambda u: (200, b""))

    def test_chequear(self):
        lista = [fuentes._normalizar(f) for f in (
            {"id": "a", "url": "https://bien.ejemplo"}, {"id": "b", "url": "https://mal.ejemplo"}, {"id": "c", "url": ""})]

        def abrir(url):
            if "mal" in url:
                raise OSError("caído")
            return 200, b""
        r = fuentes.chequear(lista, pausa=0, abrir=abrir)
        self.assertEqual([x[2] for x in r], ["200", "falla: OSError", "sin dirección"])
        self.assertIn("Responden: 1 de 3", fuentes.informe_chequeo(r))

    def test_solo_http(self):
        with self.assertRaises(ValueError):
            fuentes._abrir("file:///etc/passwd")


class TestServicios(unittest.TestCase):
    def test_servicios_y_doc(self):
        from abogadomateocano.cli import SERVICIOS
        self.assertIn("Dr. Mateo Cano", SERVICIOS)
        self.assertIn("gratis", SERVICIOS)
        with open(os.path.join(RAIZ, "docs", "SERVICIOS.md"), encoding="utf-8") as fh:
            doc = fh.read()
        self.assertIn("abogadomateocano", doc)
        for palabra in ("garantizamos", "ganamos", "100 %"):
            self.assertNotIn(palabra, doc.lower())


class TestParaQuien(unittest.TestCase):
    def test_comandos_y_recetas_existen(self):
        import re
        import yaml
        with open(os.path.join(RAIZ, "docs", "PARA_QUIEN.md"), encoding="utf-8") as fh:
            doc = fh.read()
        with open(os.path.join(RAIZ, "abogadomateocano", "cli.py"), encoding="utf-8") as fh:
            comandos = set(re.findall(r'add_parser\("([a-z-]+)"', fh.read()))
        usados = {c.split()[0] for c in re.findall(r"`([a-z-]+(?: --[a-z_]+)?(?: [a-z_]+)?)`", doc)}
        self.assertTrue(usados and usados <= comandos, usados - comandos)
        nombres = set()
        for a in os.listdir(os.path.join(RAIZ, "recetas")):
            with open(os.path.join(RAIZ, "recetas", a), encoding="utf-8") as fh:
                d = yaml.safe_load(fh)
            if isinstance(d, dict) and "nombre" in d and "documentos" in d:
                nombres.add(d["nombre"])
        citadas = set(re.findall(r"\*([^*]+)\*", re.sub(r"\*\*[^*]+\*\*", "", doc)))
        self.assertTrue(citadas and citadas <= nombres, citadas - nombres)


if __name__ == "__main__":
    unittest.main()


class TestRevisionesExternas(unittest.TestCase):
    """Arreglos de la tercera revisión externa del bot y respuestas de otras IA, verificados uno por uno."""

    def setUp(self):
        import tempfile
        from abogadomateocano import bot
        self.bot = bot
        self.tmp = tempfile.TemporaryDirectory()
        self._uso, self._carpeta = bot.USO, bot.CARPETA
        bot.USO = os.path.join(self.tmp.name, "uso.csv")
        bot.CARPETA = os.path.join(self.tmp.name, "celular")
        env = self.enviados = []

        class B(bot.Bot):
            def decir(self, t, chat=None, botones=None):
                env.append((str(chat or self.chat), t, botones))

            def _api(self, m, d=None, timeout=40):
                return {}

        # el chat de avisos es un grupo (-100); el dueño es el 1
        self.b = B(token="x", chat="-100", usuario="1", equipo=bot.leer_equipo("2:Ana:colega,3:Juan"))

    def tearDown(self):
        self.bot.USO, self.bot.CARPETA = self._uso, self._carpeta
        self.tmp.cleanup()

    def _msg(self, uid, texto, chat=None, tipo="private"):
        return {"message": {"chat": {"id": int(chat or uid), "type": tipo}, "from": {"id": int(uid)}, "text": texto}}

    def test_duenio_en_grupo_no_recibe_respuestas_en_el_grupo(self):
        self.b._atender(self._msg(1, "/tapar a@b.com", chat=-100, tipo="group"))
        self.assertEqual(self.enviados, [])
        self.b._atender(self._msg(1, "/tapar a@b.com"))
        self.assertEqual(self.enviados[-1][0], "1")

    def test_espejo_y_ayuda_van_al_privado_sin_contenido(self):
        self.b._atender(self._msg(2, "/ayudame tengo el expediente 123 con datos"))
        avisos = [t for c, t, _ in self.enviados if c == "1"]
        self.assertTrue(any("pide ayuda" in t for t in avisos))
        self.assertFalse(any("123" in t for t in avisos))
        self.assertFalse(any(c == "-100" for c, _, _ in self.enviados))

    def test_rol_por_defecto_lector_e_ids_raros(self):
        descartes = []
        eq = self.bot.leer_equipo("3:Juan,-5:Grupo:colega,abc:x,,7:Eva:jefe", descartes)
        self.assertEqual(eq, {"3": ("Juan", "lector"), "7": ("Eva", "lector")})
        self.assertEqual(len(descartes), 2)

    def test_orden_nueva_cancela_boton_pendiente(self):
        quien = self.b.identificar(self._msg(2, "x")["message"])
        self.b.boton("plazo", quien)
        self.b.responder("/menu", quien)
        self.assertEqual(self.b._est(quien)["espera"], "")

    def test_boton_pase_respeta_permisos(self):
        from unittest import mock
        from abogadomateocano.bot import Quien
        with mock.patch.object(self.bot, "LECTOR", {"/menu"}):
            texto, _ = self.b.boton("pase", Quien("3", "3", "Juan", "lector"))
        self.assertIn("no está habilitada", texto)

    def test_solo_envia_archivos_de_la_carpeta(self):
        os.makedirs(self.bot.CARPETA, exist_ok=True)
        afuera = os.path.join(self.tmp.name, "secreto.txt")
        with open(afuera, "w", encoding="utf-8") as fh:
            fh.write("x")
        with self.assertRaises(PermissionError):
            self.b.mandar_archivo(os.path.join(self.bot.CARPETA, "..", "secreto.txt"))

    def test_registro_no_guarda_el_texto_del_archivo(self):
        quien = self.b.identificar(self._msg(2, "x")["message"])
        self.b.bajar = lambda doc: os.path.join(self.tmp.name, "nota.txt")
        with open(os.path.join(self.tmp.name, "nota.txt"), "w", encoding="utf-8") as fh:
            fh.write("Texto de prueba.")
        self.b.archivo({"file_id": "f"}, quien, "confidencial cliente Pérez")
        with open(self.bot.USO, encoding="utf-8") as fh:
            uso = fh.read()
        self.assertIn("archivo revisar", uso)
        self.assertNotIn("confidencial", uso)

    def test_supresion_y_formulas(self):
        from abogadomateocano import legislar
        vigente = "ARTÍCULO 1°.- Uno.\nARTÍCULO 2°.- Rige la Ley 1 y sus modificatorias, salvo excepción.\nARTÍCULO 3°.- De forma."
        modif = ('ARTÍCULO 1°.- Suprímese en el artículo 2° la expresión "y sus modificatorias".\n'
                 "ARTÍCULO 2°.- Renuméranse los artículos 2 y 3.")
        _, arts, notas, avisos = legislar.aplicar_modificaciones(vigente, modif)
        self.assertEqual(dict(arts)["2"], "Rige la Ley 1, salvo excepción.")
        self.assertIn("supresión", notas["2"])
        self.assertEqual(len(avisos), 1)
        self.assertIn("renumera", avisos[0])
        textos = " ".join(a[2] for a in legislar.controlar_norma(
            "ARTÍCULO 1°.- Modifícase el artículo 2 de la Ley 5.\n"
            "ARTÍCULO 2°.- Derógase la Ley 4 en todo lo que se oponga a la presente.\nARTÍCULO 3°.- Comuníquese."))
        self.assertIn("Modifícase", textos)
        self.assertIn("Derogación genérica", textos)

    def test_requisitos_nuevos(self):
        import yaml
        with open(os.path.join(RAIZ, "recetas", "requisitos_expediente.yaml"), encoding="utf-8") as fh:
            t = yaml.safe_load(fh)["tramites"]
        docs = {k: " ".join(d["documento"] for d in v["documentos"]) for k, v in t.items()}
        self.assertIn("adjudicación", docs["licitacion"])
        self.assertIn("currículum", docs["locacion_servicios"])
        self.assertIn("declaración jurada", docs["ayuda_economica"])
        self.assertIn("libre deuda", docs["concesion_espacio"])


class TestWindows(unittest.TestCase):
    """Fallas encontradas al probar en una PC con Windows (08-12-2026)."""

    def test_nombre_con_dos_puntos_no_se_toma_como_unidad(self):
        from abogadomateocano.bot import _nombre_seguro
        self.assertEqual(_nombre_seguro("a:b?.pdf"), "a_b_.pdf")
        self.assertEqual(_nombre_seguro("C:\\\\carpeta\\\\nota.pdf"), "nota.pdf")
        self.assertEqual(_nombre_seguro("../../secreto.txt"), "secreto.txt")

    def test_motivo_de_falla_en_palabras(self):
        import ssl
        import urllib.error
        self.assertIn("certificado", fuentes._motivo(urllib.error.URLError(ssl.SSLCertVerificationError("CERTIFICATE_VERIFY_FAILED"))))
        self.assertIn("403", fuentes._motivo(urllib.error.HTTPError("https://x", 403, "Forbidden", {}, None)))
        self.assertIn("cortó", fuentes._motivo(ConnectionResetError()))
