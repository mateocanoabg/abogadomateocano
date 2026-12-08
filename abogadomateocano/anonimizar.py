"""Tapar datos personales de un documento antes de publicarlo o compartirlo.

Reemplaza DNI, CUIT/CUIL, CBU/CVU, correos, teléfonos, domicilios, números de
expediente y nombres de personas (los que vienen después de "Sr.", "Sra.",
"Dr.", "agente", etc. o antes de un DNI o CUIT) por marcas como [PERSONA_1].
La misma persona recibe siempre la misma marca.

Deja aparte una tabla privada (marca = dato real) para poder volver atrás.
Esa tabla NO se comparte. Es una ayuda: quien publica revisa el resultado.
"""

import csv
import os
import re

from . import patrones

_MAY = r"[A-ZÁÉÍÓÚÑ]"
_PAL = rf"(?:{_MAY}[a-záéíóúñü]+|{_MAY}{{2,}})"
_NOMBRE = rf"{_PAL}(?:\s+(?:de\s+la\s+|del\s+|de\s+)?{_PAL}){{1,4}}"
TITULOS = (r"(?:Sr\.?|Sra\.?|Srta\.?|señor|señora|Señor|Señora|Dr\.?|Dra\.?|Lic\.?|Ing\.?|Cdor\.?|Cdora\.?|"
           r"Arq\.?|Prof\.?|D\.|Dña\.?|agente|ciudadan[oa]|causante|vecin[oa]|alumn[oa]|beneficiari[oa]|"
           r"interesad[oa]|peticionante|requirente|titular)")

# Cada regla tapa el grupo "d" (o todo lo encontrado si no tiene grupo "d")
REGLAS = [
    ("EXPEDIENTE", patrones.PATRONES["documento_gde"]),
    ("EXPEDIENTE", re.compile(r"\b(?:EX|IF|RS|DI|NO|PV|ME)-\d{4}-\d{6,8}\b")),
    ("CORREO", patrones.PATRONES["email"]),
    ("CBU", re.compile(r"\b\d{22}\b")),
    ("CUIT", patrones.PATRONES["cuit"]),
    ("DNI", re.compile(r"(?i)\b(?:D\.N\.I\.?|DNI|L\.E\.|L\.C\.)\s*(?:N[°º.o]*\s*)?:?\s*(?P<d>\d{1,2}\.?\d{3}\.?\d{3})\b")),
    ("DNI", re.compile(r"\b\d{1,2}\.\d{3}\.\d{3}\b(?!,\d)")),
    ("TELEFONO", re.compile(r"(?i)\b(?:tel[eé]fono|tel\.|cel\.|celular|whatsapp|m[oó]vil)\s*:?\s*(?P<d>[+\d][\d\s()-]{6,18}\d)")),
    ("DOMICILIO", re.compile(r"(?i)\bdomicili(?:o|ad[oa])(?:\s+(?:real|legal|especial|constituido))?\s*(?:en|:)\s+(?P<d>[^,;\n]{4,80}?)(?=[,;\n]|\s+de\s+(?:la|esta)\s+ciudad)")),
    ("PERSONA", re.compile(rf"\b{TITULOS}\s+(?P<d>{_NOMBRE})")),
    ("PERSONA", re.compile(rf"(?P<d>{_NOMBRE})(?=,?\s+(?:D\.?N\.?I\.?|CUI[TL]|L\.?E\.?|L\.?C\.?)\b)")),
]

# Palabras que nunca se tapan como nombre aunque estén en mayúsculas
NO_PERSONA = {"MINISTERIO", "SECRETARIA", "SECRETARÍA", "DIRECCION", "DIRECCIÓN", "PROVINCIA", "MUNICIPALIDAD",
              "GOBIERNO", "ESTADO", "REPUBLICA", "REPÚBLICA", "ARGENTINA", "NACION", "NACIÓN", "SOCIEDAD", "S.A.",
              "S.R.L.", "COOPERATIVA", "ASOCIACION", "ASOCIACIÓN", "FUNDACION", "FUNDACIÓN", "EMPRESA"}


class Tapador:
    def __init__(self, tipos=None):
        self.tabla = {}       # dato real -> marca
        self.contador = {}
        self.tipos = set(tipos) if tipos else None

    def marca(self, tipo, valor):
        valor = valor.strip()
        if valor in self.tabla:
            return self.tabla[valor]
        self.contador[tipo] = self.contador.get(tipo, 0) + 1
        m = f"[{tipo}_{self.contador[tipo]}]"
        self.tabla[valor] = m
        return m

    def tapar(self, texto):
        for tipo, regla in REGLAS:
            if self.tipos and tipo not in self.tipos:
                continue

            def cambiar(m, tipo=tipo):
                todo = m.group(0)
                g = "d" if "d" in m.re.groupindex else 0
                valor = m.group(g)
                if not valor or not valor.strip() or valor.startswith("["):
                    return todo
                if tipo == "PERSONA" and any(p.upper().strip(",.") in NO_PERSONA for p in valor.split()):
                    return todo
                a, b = m.start(g) - m.start(0), m.end(g) - m.start(0)
                return todo[:a] + self.marca(tipo, valor.strip()) + todo[b:]
            texto = regla.sub(cambiar, texto)
        # Una persona ya tapada se tapa también cuando aparece sola más adelante
        for valor, marca in sorted(self.tabla.items(), key=lambda x: -len(x[0])):
            if marca.startswith("[PERSONA") and len(valor) > 5:
                texto = texto.replace(valor, marca)
        return texto

    def inversa(self):
        return {m: v for v, m in self.tabla.items()}


def tapar_texto(texto, tipos=None):
    t = Tapador(tipos)
    return t.tapar(texto), t.inversa()


def _parrafos_docx(doc):
    for p in doc.paragraphs:
        yield p
    for tabla in doc.tables:
        for fila in tabla.rows:
            for celda in fila.cells:
                yield from celda.paragraphs
    for seccion in doc.sections:
        for parte in (seccion.header, seccion.footer):
            yield from parte.paragraphs


def anonimizar_archivo(ruta, carpeta_salida, tipos=None):
    """Devuelve (archivo tapado .docx, tabla privada .csv, cantidad de datos tapados)."""
    import docx
    os.makedirs(carpeta_salida, exist_ok=True)
    base = os.path.splitext(os.path.basename(ruta))[0]
    destino = os.path.join(carpeta_salida, base + "_tapado.docx")
    t = Tapador(tipos)
    if ruta.lower().endswith(".docx"):
        doc = docx.Document(ruta)
        for p in _parrafos_docx(doc):
            original = p.text
            nuevo = t.tapar(original)
            if nuevo != original and p.runs:
                p.runs[0].text = nuevo
                for r in p.runs[1:]:
                    r.text = ""
    else:
        from . import extraer
        doc = docx.Document()
        for pg in extraer.leer(ruta):
            doc.add_paragraph(f"[pág. {pg.numero}]")
            for linea in t.tapar(pg.texto).split("\n"):
                doc.add_paragraph(linea)
    cp = doc.core_properties
    cp.author = ""
    cp.last_modified_by = ""
    cp.comments = ""
    doc.save(destino)
    from .textos import celda_csv
    tabla = os.path.join(carpeta_salida, base + "_TABLA_PRIVADA_no_compartir.csv")
    with open(tabla, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["marca", "dato real"])
        for marca, valor in sorted(t.inversa().items()):
            w.writerow([marca, celda_csv(valor)])
    return destino, tabla, len(t.tabla)
