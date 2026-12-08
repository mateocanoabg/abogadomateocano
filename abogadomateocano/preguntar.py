"""Preguntale al expediente, sin IA y sin internet.

Lee los PDF, Word o txt página por página, los parte en fragmentos y devuelve
los más parecidos a la pregunta, cada uno con su archivo y página. Usa el
método BM25 (el mismo de los buscadores), escrito acá en pocas líneas.
Sirve para ubicar rápido "dónde dice" algo en un expediente de 300 páginas.
"""

import math
import re
import unicodedata
from collections import Counter

from . import extraer

VACIAS = set("""a al algo ante antes con contra cual cuales cuando de del desde donde dos e el ella ellas
ellos en entre era es esa ese eso esta este esto fue ha han hasta la las le les lo los mas me mi muy
no nos o para pero por que se segun ser si sin sobre su sus tambien te tiene un una uno unos unas y ya
cual que quien como dice dicen hay""".split())


def normalizar(texto):
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def palabras(texto):
    salida = []
    for p in re.findall(r"[a-z0-9]+", normalizar(texto)):
        if p in VACIAS or len(p) < 2:
            continue
        # raíz simple: plural y algunas terminaciones frecuentes
        for fin in ("aciones", "acion", "mente", "es", "s"):
            if len(p) > len(fin) + 3 and p.endswith(fin):
                p = p[: -len(fin)]
                break
        salida.append(p)
    return salida


def fragmentos(paginas, largo=700):
    """Parte cada página en tramos de ~largo caracteres, cortando en párrafos."""
    salida = []
    for pg in paginas:
        bloque = ""
        for parrafo in re.split(r"\n\s*\n|\n(?=[A-ZÁÉÍÓÚÑ0-9])", pg.texto):
            parrafo = parrafo.strip()
            if not parrafo:
                continue
            if bloque and len(bloque) + len(parrafo) > largo:
                salida.append((pg, bloque))
                bloque = ""
            bloque = (bloque + "\n" + parrafo).strip()
        if bloque:
            salida.append((pg, bloque))
    return salida


class Indice:
    def __init__(self, paginas, k1=1.5, b=0.75):
        self.partes = fragmentos(paginas)
        self.tokens = [palabras(t) for _, t in self.partes]
        self.k1, self.b = k1, b
        self.prom = (sum(len(t) for t in self.tokens) / len(self.tokens)) if self.tokens else 0
        df = Counter()
        for t in self.tokens:
            df.update(set(t))
        n = len(self.tokens)
        self.idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in df.items()}
        self.tf = [Counter(t) for t in self.tokens]

    def puntaje(self, i, consulta):
        tf, largo, s = self.tf[i], len(self.tokens[i]), 0.0
        for w in consulta:
            if w not in tf:
                continue
            f = tf[w]
            s += self.idf.get(w, 0) * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * largo / (self.prom or 1)))
        return s

    def buscar(self, pregunta, n=5):
        consulta = palabras(pregunta)
        if not consulta or not self.partes:
            return []
        ranking = sorted(((self.puntaje(i, consulta), i) for i in range(len(self.partes))), reverse=True)
        salida = []
        for s, i in ranking[:n]:
            if s <= 0:
                break
            pg, texto = self.partes[i]
            salida.append({"origen": pg.origen, "puntaje": round(s, 2), "texto": texto})
        return salida


def preguntar(rutas, pregunta, n=5, usar_ocr=True):
    paginas = extraer.leer_varios(rutas, usar_ocr=usar_ocr)
    return Indice(paginas).buscar(pregunta, n)


def informe(resultados, pregunta):
    if not resultados:
        return f"No encontré nada parecido a: {pregunta}"
    lineas = [f"Pregunta: {pregunta}", ""]
    for i, r in enumerate(resultados, 1):
        lineas.append(f"{i}. [{r['origen']}]")
        lineas.append("   " + r["texto"].replace("\n", "\n   "))
        lineas.append("")
    lineas.append("Citá siempre la página. Es una búsqueda por palabras: leé el original antes de usarlo.")
    return "\n".join(lineas)
