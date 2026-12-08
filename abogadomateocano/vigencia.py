"""Semáforo de vigencia de citas: avisa si un texto cita una norma que ya no rige como se la suele citar.

Usa la tabla editable recetas/vigencia_normas.json (solo filas cotejadas con el texto oficial).
No dice que una cita esté bien: solo marca las que figuran en la tabla. Lo demás hay que leerlo.
"""

import json
import os
import re

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TABLA = os.path.join(RAIZ, "recetas", "vigencia_normas.json")

TIPOS = {"ley": "ley", "decreto": "decreto", "dto": "decreto", "resolucion": "resolucion", "res": "resolucion", "rg": "resolucion"}
ALIAS = {"lct": ("ley", "20744"), "ley de contrato de trabajo": ("ley", "20744"), "ley de bases": ("ley", "27742")}

CITA = re.compile(
    r"(?i)\b(ley|decreto|dto\.?|resoluci[oó]n(?:\s+general)?(?:\s+igj)?|res\.(?:\s*gral\.)?(?:\s*igj)?|rg(?:\s+igj)?)\s*(?:n(?:ro|°|º|\.)?\s*\.?\s*)?(\d{1,2}(?:\.\d{3})|\d{1,6})(?:\s*/\s*(\d{2,4}))?"
)
ALIAS_RE = re.compile(r"(?i)\b(lct|ley de contrato de trabajo|ley de bases)\b")
ART = re.compile(r"(?i)^[\s,(]*(?:arts?\.?|art[ií]culos?)\s*(\d{1,4}(?:\s*(?:bis|ter))?)((?:\s*(?:,|y|a|al)\s*\d{1,4})*)")


def cargar(ruta=None):
    with open(ruta or TABLA, encoding="utf-8") as f:
        return json.load(f)["normas"]


def _sin_tilde(t):
    return t.lower().replace("ó", "o")


def _arts(texto_despues):
    m = ART.match(texto_despues[:60])
    if not m:
        return []
    nums = [int(re.match(r"\d+", m.group(1)).group())]
    nums += [int(x) for x in re.findall(r"\d{1,4}", m.group(2) or "")]
    return nums


ART_ANTES = re.compile(r"(?i)\barts?\.?\s*(\d{1,4})(?:\s*(?:bis|ter))?\s*(?:,?\s*(?:de\s+la|del|de)\s*)?$")


def _arts_antes(texto_antes):
    m = ART_ANTES.search(texto_antes[-30:])
    return [int(m.group(1))] if m else []


def citas(texto):
    """Lista de citas: tipo, numero, anio, articulos, posicion, texto citado."""
    out = []
    for m in CITA.finditer(texto or ""):
        tipo = TIPOS.get(_sin_tilde(m.group(1)).split()[0].rstrip("."), "")
        anio = m.group(3) or ""
        if anio and len(anio) == 2:
            anio = ("20" if int(anio) < 50 else "19") + anio
        out.append({"tipo": tipo, "numero": m.group(2).replace(".", ""), "anio": anio,
                    "articulos": _arts(texto[m.end():]) or _arts_antes(texto[:m.start()]), "pos": m.start(), "cita": m.group(0)})
    for m in ALIAS_RE.finditer(texto or ""):
        tipo, num = ALIAS[m.group(1).lower()]
        out.append({"tipo": tipo, "numero": num, "anio": "", "articulos": _arts(texto[m.end():]) or _arts_antes(texto[:m.start()]),
                    "pos": m.start(), "cita": m.group(0)})
    return sorted(out, key=lambda c: c["pos"])


def _en_rango(n, rangos):
    for r in rangos:
        a, _, b = str(r).partition("-")
        if int(a) <= n <= int(b or a):
            return True
    return False


def revisar(texto, normas=None):
    """Devuelve avisos: cada uno con la cita, la fila de la tabla y el nivel (rojo o amarillo)."""
    normas = normas if normas is not None else cargar()
    avisos = []
    for c in citas(texto):
        for n in normas:
            if n["tipo"] != c["tipo"] or n["numero"] != c["numero"]:
                continue
            if n.get("anio") and c["anio"] and n["anio"] != c["anio"]:
                continue
            if n.get("organismo"):
                cerca = (texto or "")[max(0, c["pos"] - 40):c["pos"] + len(c["cita"]) + 15].lower()
                if n["organismo"].lower() not in cerca:
                    continue
            if n.get("articulos"):
                if c["articulos"]:
                    if not any(_en_rango(a, n["articulos"]) for a in c["articulos"]):
                        continue
                    nivel = "rojo"
                else:
                    nivel = "amarillo"
            else:
                nivel = "rojo" if n.get("anio") == c["anio"] or not n.get("anio") else "amarillo"
            avisos.append({"cita": c["cita"], "articulos": c["articulos"], "nivel": nivel, "norma": n})
    return avisos


def informe(avisos, total_citas=None):
    if not avisos:
        pie = f" (citas leídas: {total_citas})" if total_citas is not None else ""
        return "Ninguna cita figura en la tabla de normas que ya no rigen" + pie + ". Eso no prueba que estén vigentes: leé las que no conozcas."
    lineas = [f"Citas para revisar: {len(avisos)}"]
    for a in avisos:
        n = a["norma"]
        arts = f" art. {', '.join(map(str, a['articulos']))}" if a["articulos"] else ""
        alc = f" Alcance: {n['alcance']}." if n.get("alcance") else ""
        marca = "ROJO" if a["nivel"] == "rojo" else "AMARILLO (la tabla marca solo algunos artículos; mirá cuál citás)"
        lineas.append(f"- [{marca}] {a['cita']}{arts}: {n['estado']} por {n['por']} desde {n['desde']}.{alc} {n.get('nota', '')}".rstrip())
    lineas.append("La tabla se edita en recetas/vigencia_normas.json. Confirmá con el texto oficial antes de cambiar la cita.")
    return "\n".join(lineas)
