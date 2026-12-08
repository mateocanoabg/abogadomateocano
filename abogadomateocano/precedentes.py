"""Qué fallos pesan más dentro de un conjunto de fallos que cargás vos, sin IA y sin internet.

Idea tomada del análisis de redes de citas (PageRank con peso por antigüedad), como el
método JurisRank de Ignacio Adrián Lerer (2026). Este módulo es código propio: no usa su
servicio, su API ni sus datos, y sus puntajes NO son los de JurisRank.

Cómo funciona:
1. Lee una carpeta de fallos (.txt, .docx o .pdf). La clave de cada fallo sale del nombre del
   archivo (por ejemplo "Fallos 347-802.pdf" o "Sent 18-22.docx") o de un indice.csv con las
   columnas archivo, clave, caratula y fecha.
2. Busca en cada texto las citas a otros fallos: "Fallos 347:802", "Sent. 18/22", o la carátula.
3. Arma la red (quién cita a quién) y calcula un puntaje: un fallo pesa más si lo citan
   fallos que a su vez pesan; las citas recientes cuentan más que las viejas.
4. Devuelve el ranking, con la cantidad de fallos cargados, las citas recibidas y los fallos
   posteriores que lo citan (para ver si alguno cambió el criterio: eso lo decide quien lee).

El puntaje es relativo a la carpeta: con otra carpeta cambia. No dice si un fallo está
vigente ni si sostiene lo que se le atribuye: eso se lee en el fallo.
"""

import csv
import datetime as dt
import os
import re
import unicodedata

from . import textos

EXT = (".txt", ".docx", ".pdf", ".md")

PATRONES = [
    ("fallos", re.compile(r"(?i)\bfallos\s*:?\s*(\d{2,3})\s*[:/\-]\s*(\d{1,5})")),
    ("sent", re.compile(r"(?i)\b(?:sent(?:encia)?|s\.)\s*\.?\s*(?:n[°ºo.]*\s*)?(\d{1,4})\s*[/\-]\s*(\d{2,4})")),
]


def _norm(t):
    t = unicodedata.normalize("NFD", str(t or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def _clave(tipo, a, b):
    if tipo == "fallos":
        return f"Fallos {int(a)}:{int(b)}"
    b = int(b)
    b = b % 100 if b > 99 else b
    return f"Sent. {int(a)}/{b:02d}"


def claves_en(texto):
    """Todas las claves de fallos citadas en un texto, sin repetir."""
    vistas = []
    for tipo, pat in PATRONES:
        for m in pat.finditer(texto or ""):
            k = _clave(tipo, m.group(1), m.group(2))
            if k not in vistas:
                vistas.append(k)
    return vistas


def _leer(ruta):
    if ruta.lower().endswith((".txt", ".md")):
        with open(ruta, encoding="utf-8", errors="replace") as f:
            return f.read()
    from . import extraer
    return "\n".join(p.texto for p in extraer.leer(ruta))


def cargar_carpeta(carpeta):
    """Devuelve lista de dicts: archivo, clave, caratula, fecha, texto."""
    indice = {}
    ruta_ind = os.path.join(carpeta, "indice.csv")
    if os.path.exists(ruta_ind):
        with open(ruta_ind, encoding="utf-8-sig") as f:
            muestra = f.read(2048)
            f.seek(0)
            sep = ";" if muestra.count(";") > muestra.count(",") else ","
            for r in csv.DictReader(f, delimiter=sep):
                r = {k.strip().lower(): (v or "").strip() for k, v in r.items() if k}
                if r.get("archivo"):
                    indice[r["archivo"]] = r
    fallos = []
    for nombre in sorted(os.listdir(carpeta)):
        if not nombre.lower().endswith(EXT) or nombre.lower() == "indice.csv":
            continue
        try:
            texto = _leer(os.path.join(carpeta, nombre))
        except Exception as e:  # un archivo dañado no frena el resto
            fallos.append({"archivo": nombre, "error": str(e)})
            continue
        base = os.path.splitext(nombre)[0]
        meta = indice.get(nombre, {})
        clave = meta.get("clave") or (claves_en(base.replace("-", ":", 1) if base.lower().startswith("fallos") else base.replace("-", "/", 1)) or [base])[0]
        fecha = textos.leer_fecha(meta.get("fecha", "")) if meta.get("fecha") else None
        if not fecha:
            fecha = textos.leer_fecha(texto[:1500])
        fallos.append({"archivo": nombre, "clave": clave, "caratula": meta.get("caratula", ""), "fecha": fecha, "texto": texto})
    return fallos


def red(fallos):
    """Aristas citante -> citado dentro de la carpeta, y citas a fallos que no están en la carpeta."""
    validos = [f for f in fallos if "error" not in f]
    por_clave = {f["clave"]: f for f in validos}
    caratulas = {_norm(f["caratula"]): f["clave"] for f in validos if len(_norm(f["caratula"])) >= 12}
    aristas, externas = [], {}
    for f in validos:
        citadas = set(claves_en(f["texto"]))
        norm = _norm(f["texto"])
        for car, k in caratulas.items():
            if car in norm:
                citadas.add(k)
        citadas.discard(f["clave"])
        for k in citadas:
            if k in por_clave:
                aristas.append((f["clave"], k))
            else:
                externas[k] = externas.get(k, 0) + 1
    return aristas, externas


def puntaje(fallos, aristas, hoy=None, vida_media=10.0, amortiguacion=0.85, vueltas=100):
    """PageRank con peso por antigüedad de la cita: una cita de hace `vida_media` años vale la mitad."""
    hoy = hoy or dt.date.today()
    nodos = [f["clave"] for f in fallos if "error" not in f]
    if not nodos:
        return {}
    fecha = {f["clave"]: f.get("fecha") for f in fallos if "error" not in f}
    salientes = {n: [] for n in nodos}
    for a, b in aristas:
        edad = ((hoy - fecha[a]).days / 365.25) if fecha.get(a) else vida_media
        salientes[a].append((b, 0.5 ** (max(edad, 0) / vida_media)))
    n = len(nodos)
    pr = {k: 1 / n for k in nodos}
    for _ in range(vueltas):
        nuevo = {k: (1 - amortiguacion) / n for k in nodos}
        sumidero = 0.0
        for a in nodos:
            total = sum(p for _, p in salientes[a])
            if total == 0:
                sumidero += pr[a]
                continue
            for b, p in salientes[a]:
                nuevo[b] += amortiguacion * pr[a] * p / total
        for k in nodos:
            nuevo[k] += amortiguacion * sumidero / n
        pr = nuevo
    mx = max(pr.values()) or 1
    return {k: v / mx for k, v in pr.items()}


def analizar(carpeta, hoy=None, vida_media=10.0):
    hoy = hoy or dt.date.today()
    fallos = cargar_carpeta(carpeta)
    aristas, externas = red(fallos)
    pts = puntaje(fallos, aristas, hoy, vida_media)
    validos = {f["clave"]: f for f in fallos if "error" not in f}
    filas = []
    for k, p in pts.items():
        citantes = sorted({a for a, b in aristas if b == k})
        f = validos[k]
        posteriores = [c for c in citantes if f.get("fecha") and validos[c].get("fecha") and validos[c]["fecha"] > f["fecha"]]
        recientes = [c for c in citantes if validos[c].get("fecha") and (hoy - validos[c]["fecha"]).days <= 5 * 365]
        filas.append({"clave": k, "caratula": f.get("caratula", ""), "fecha": f.get("fecha"), "puntaje": round(p, 3),
                      "citas": len(citantes), "recientes": len(recientes), "citado_por": citantes,
                      "posteriores": posteriores, "cita": sorted({b for a, b in aristas if a == k})})
    filas.sort(key=lambda x: (-x["puntaje"], -x["citas"]))
    return {"fallos": len(validos), "errores": [f["archivo"] for f in fallos if "error" in f], "aristas": len(aristas),
            "ranking": filas, "externas": sorted(externas.items(), key=lambda x: -x[1]), "hoy": hoy, "vida_media": vida_media}


def nivel(p, citas):
    if citas == 0:
        return "sin citas en la carpeta"
    if p >= 0.8:
        return "el más citado de la carpeta"
    if p >= 0.5:
        return "muy citado"
    if p >= 0.25:
        return "citado"
    return "poco citado"


def informe(r, maximo=25):
    if not r["fallos"]:
        return "No encontré fallos en la carpeta (.txt, .docx, .pdf)."
    lineas = [f"Red de citas: {r['fallos']} fallos cargados, {r['aristas']} citas entre ellos "
              f"(una cita de hace {r['vida_media']:g} años vale la mitad que una de hoy)."]
    if r["aristas"] == 0:
        lineas.append("Ningún fallo de la carpeta cita a otro de la carpeta: el puntaje no dice nada todavía. "
                      "Revisá que los nombres de archivo tengan la clave (ej. 'Fallos 347-802.pdf' o 'Sent 18-22.docx').")
    lineas.append("")
    for i, f in enumerate(r["ranking"][:maximo], 1):
        car = f" {f['caratula']}" if f["caratula"] else ""
        lineas.append(f"{i}. {f['clave']}{car} ({_fecha(f['fecha'])}): puntaje {f['puntaje']:.2f}, {nivel(f['puntaje'], f['citas'])}; "
                      f"lo citan {f['citas']} fallo(s), {f['recientes']} de los últimos 5 años.")
        if f["posteriores"]:
            lineas.append("   Leer si alguno de estos posteriores cambió el criterio: " + ", ".join(f["posteriores"][:6]))
    if r["externas"]:
        lineas.append("")
        lineas.append("Citados que no están en la carpeta (conviene sumarlos): " +
                      ", ".join(f"{k} ({n})" for k, n in r["externas"][:15]))
    if r["errores"]:
        lineas.append("No se pudieron leer: " + ", ".join(r["errores"]))
    lineas.append("")
    lineas.append("El puntaje es relativo a esta carpeta. Antes de citar, leer el fallo y cotejarlo con la fuente oficial.")
    return "\n".join(lineas)


def _fecha(f):
    return f"{f:%d/%m/%Y}" if f else "sin fecha"


def guardar_csv(r, destino):
    with open(destino, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["puesto", "clave", "caratula", "fecha", "puntaje", "citas", "citas_ultimos_5_anios", "citado_por", "cita_a"])
        for i, x in enumerate(r["ranking"], 1):
            w.writerow([i, x["clave"], textos.celda_csv(x["caratula"]), _fecha(x["fecha"]), x["puntaje"], x["citas"],
                        x["recientes"], ", ".join(x["citado_por"]), ", ".join(x["cita"])])
    return destino
