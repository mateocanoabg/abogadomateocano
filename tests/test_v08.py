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
