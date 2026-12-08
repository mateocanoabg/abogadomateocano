"""Lenguaje claro: marca lo que se puede decir más simple.

Sirve para notas, resoluciones e informes que lee la ciudadanía. Señala
oraciones y párrafos largos, expresiones que tienen una forma más simple
(recetas/lenguaje_claro.yaml), "el mismo" usado como pronombre, siglas sin
explicar y textos largos en mayúsculas. Da un índice de lectura aproximado
(fórmula de Fernández Huerta). No cambia nada: sugiere.
"""

import os
import re

RUTA = os.path.join(os.path.dirname(__file__), "..", "recetas", "lenguaje_claro.yaml")
SIGLAS_CONOCIDAS = {"DNI", "CUIT", "CUIL", "CBU", "CVU", "IVA", "ARCA", "AFIP", "GDE", "ANSES", "PDF", "SA", "SRL",
                    "SAS", "CABA", "ART", "N°", "EX", "IF", "RS", "NO", "PV", "ME", "S", "D", "OK"}


def cargar(ruta=None):
    import yaml
    with open(ruta or RUTA, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def oraciones(texto):
    # No corta en abreviaturas frecuentes ni en números con punto
    t = re.sub(r"\b(Sr|Sra|Dr|Dra|Lic|Ing|Art|art|inc|Inc|N|fs|Expte|pág|ej|etc)\.", r"\1<p>", texto)
    t = re.sub(r"(\d)\.(\d)", r"\1<p>\2", t)
    partes = re.split(r"(?<=[.!?;:])\s+|\n\s*\n", t)
    return [p.replace("<p>", ".").strip() for p in partes if p.strip()]


def silabas(palabra):
    p = palabra.lower()
    grupos = re.findall(r"[aeiouáéíóúü]+", p)
    n = 0
    for g in grupos:
        # hiato con vocal fuerte acentuada o dos fuertes: cuenta dos
        fuertes = sum(1 for c in g if c in "aeoáéíóú")
        n += max(1, fuertes) if len(g) > 1 else 1
    return max(1, n)


def lecturabilidad(texto):
    pals = re.findall(r"[A-Za-zÁÉÍÓÚáéíóúÑñÜü]+", texto)
    ors = oraciones(texto)
    if len(pals) < 20 or not ors:
        return None
    p = 100 * sum(silabas(w) for w in pals) / len(pals)
    f = 100 * len(ors) / len(pals)
    return round(206.84 - 0.60 * p - 1.02 * f, 1)


def nivel(indice):
    if indice is None:
        return "texto muy corto para medir"
    for tope, nombre in ((30, "muy difícil"), (50, "difícil"), (60, "algo difícil"), (70, "normal"),
                         (80, "algo fácil"), (90, "fácil")):
        if indice < tope:
            return nombre
    return "muy fácil"


def revisar(texto, conf=None):
    conf = conf or cargar()
    lim = conf.get("limites", {})
    max_or, max_par = lim.get("palabras_por_oracion", 35), lim.get("palabras_por_parrafo", 120)
    obs = []
    for o in oraciones(texto):
        n = len(o.split())
        if n > max_or:
            obs.append(("Oración larga", f"{n} palabras: \"{o[:90]}...\"", "partirla en dos o tres"))
    for par in re.split(r"\n\s*\n", texto):
        n = len(par.split())
        if n > max_par:
            obs.append(("Párrafo largo", f"{n} palabras: \"{par.strip()[:70]}...\"", "separar por idea"))
    bajo = texto.lower()
    for e in conf.get("expresiones", []):
        frase = e["frase"].lower()
        patron = r"(?<![a-záéíóúñ])" + re.escape(frase) + r"(?![a-záéíóúñ])"
        cant = len(re.findall(patron, bajo))
        if cant:
            obs.append(("Expresión", f"\"{e['frase']}\" ({cant} vez/veces)", e["cambio"]))
    mismo = re.findall(r"(?i)\b(?:del|al|el|la|los|las|de la)\s+mism[oa]s?\b(?!\s+(?:d[ií]a|fecha|forma|manera|modo|tiempo|lugar))", texto)
    if mismo:
        obs.append(("Pronombre", f"\"el mismo / la misma\" como pronombre ({len(mismo)})", "usar él, ella, este o repetir el sustantivo"))
    siglas = set()
    toks = re.findall(r"[A-Za-zÁÉÍÓÚáéíóúÑñ.]+", texto)
    may = [t.isupper() and len(t.strip(".")) >= 2 for t in toks]
    for i, t in enumerate(toks):
        limpio = t.strip(".")
        if may[i] and 2 <= len(limpio) <= 5 and not (i > 0 and may[i - 1]) and not (i + 1 < len(toks) and may[i + 1]):
            siglas.add(limpio)
    siglas -= SIGLAS_CONOCIDAS
    sin_explicar = sorted(s for s in siglas if f"({s})" not in texto)
    if sin_explicar:
        obs.append(("Siglas", ", ".join(sin_explicar[:12]), "escribir el nombre completo la primera vez y la sigla entre paréntesis"))
    for m in re.finditer(r"(?:\b[A-ZÁÉÍÓÚÑ]{3,}\b[\s,]+){8,}", texto):
        obs.append(("Mayúsculas", f"\"{m.group(0)[:60]}...\"", "usar mayúsculas solo en títulos"))
        break
    indice = lecturabilidad(texto)
    return {"observaciones": obs, "indice": indice, "nivel": nivel(indice)}


def informe(res):
    medida = f"{res['indice']} ({res['nivel']})" if res["indice"] is not None else "no se mide (texto corto)"
    lineas = [f"Índice de lectura (Fernández Huerta, aproximado): {medida}",
              f"Sugerencias: {len(res['observaciones'])}"]
    for tipo, donde, cambio in res["observaciones"]:
        lineas.append(f"  - {tipo}: {donde} -> {cambio}")
    lineas.append("Son sugerencias: los términos técnicos que exige la norma se mantienen.")
    return "\n".join(lineas)
