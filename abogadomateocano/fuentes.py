"""Fuentes públicas: dónde buscar una ley, un decreto, un fallo, doctrina o un libro.

Lee el catálogo recetas/fuentes_publicas.yaml (normativa, boletines oficiales de cada
provincia, jurisprudencia, bibliotecas y libros gratis y legales, datos abiertos,
registros públicos y programas libres que reemplazan Office y Adobe).

Qué hace:
- buscar: filtra el catálogo por palabra, categoría o jurisdicción, sin internet.
- libros: busca un libro en Open Library y dice si se puede leer gratis.
- oai: busca tesis y artículos en un repositorio con OAI-PMH (de a una página, con pausa).
- chequear: prueba si cada dirección sigue respondiendo (una por vez, con pausa).

Reglas: solo fuentes oficiales, de acceso abierto o de dominio público. Nada de sitios de
piratería. Nada con captcha ni que pida cuenta ajena. Las consultas a registros de personas
son de a una y con una finalidad concreta (Ley 25.326).
"""

import json
import os
import time
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET  # nosec B405 - respuestas con tope de tamaño; expat >= 2.4 frena expansiones masivas

import yaml

from . import CONTACTO, FIRMA, __version__

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CATALOGO = os.path.join(RAIZ, "recetas", "fuentes_publicas.yaml")
AGENTE = f"abogadomateocano/{__version__} (consulta de fuentes publicas; {CONTACTO})"
TOPE_BYTES = 5_000_000

CATEGORIAS = {
    "normativa": "Normativa",
    "boletin": "Boletines oficiales",
    "jurisprudencia": "Jurisprudencia",
    "doctrina": "Doctrina, tesis y revistas",
    "biblioteca": "Bibliotecas y libros gratis",
    "dominio_publico": "Dominio público",
    "datos_abiertos": "Datos abiertos y API",
    "registro_publico": "Registros públicos (consulta puntual)",
    "compras": "Compras públicas",
    "tramite": "Trámites (con cuenta propia)",
    "internacional": "Exterior",
    "programa": "Programas libres y gratis",
}
ESTADOS = ("verificado", "probado", "a_verificar")
AUTOMATIZAR = ("si", "cuidado", "no")


def _plano(texto):
    t = unicodedata.normalize("NFKD", str(texto or "")).encode("ascii", "ignore").decode()
    return t.lower()


def _normalizar(f):
    f = dict(f)
    for k in ("id", "nombre", "categoria", "jurisdiccion", "url", "acceso", "sirve_para", "licencia", "estado", "nota"):
        f[k] = "" if f.get(k) is None else str(f[k])
    a = f.get("automatizar")
    f["automatizar"] = "si" if a is True else "no" if a is False else str(a or "cuidado")
    f["fecha"] = "" if f.get("fecha") is None else str(f["fecha"])
    return f


def cargar(ruta=None):
    with open(ruta or CATALOGO, encoding="utf-8") as fh:
        datos = yaml.safe_load(fh) or {}
    return [_normalizar(f) for f in datos.get("fuentes", [])]


def problemas(lista):
    """Controles del catálogo: ids repetidos, valores fuera de lista, direcciones raras."""
    errores, vistos = [], set()
    for f in lista:
        if not f["id"] or f["id"] in vistos:
            errores.append(f"id vacío o repetido: {f['id']!r}")
        vistos.add(f["id"])
        if f["categoria"] not in CATEGORIAS:
            errores.append(f"{f['id']}: categoría desconocida {f['categoria']!r}")
        if f["estado"] not in ESTADOS:
            errores.append(f"{f['id']}: estado desconocido {f['estado']!r}")
        if f["automatizar"] not in AUTOMATIZAR:
            errores.append(f"{f['id']}: automatizar desconocido {f['automatizar']!r}")
        if f["url"] and not f["url"].startswith(("https://", "http://")):
            errores.append(f"{f['id']}: la dirección tiene que empezar con https:// o http://")
        if not f["url"] and f["estado"] != "a_verificar":
            errores.append(f"{f['id']}: sin dirección tiene que quedar a_verificar")
        if f["estado"] in ("verificado", "probado") and not f["fecha"]:
            errores.append(f"{f['id']}: falta la fecha de verificación")
    return errores


def buscar(texto="", categoria="", jurisdiccion="", estado="", automatizar="", lista=None):
    lista = cargar() if lista is None else lista
    palabras = _plano(texto).split()
    salida = []
    for f in lista:
        if categoria and f["categoria"] != categoria:
            continue
        if jurisdiccion and _plano(jurisdiccion) not in _plano(f["jurisdiccion"]):
            continue
        if estado and f["estado"] != estado:
            continue
        if automatizar and f["automatizar"] != automatizar:
            continue
        pajar = _plano(" ".join((f["id"], f["nombre"], f["sirve_para"], f["nota"], f["jurisdiccion"], f["categoria"])))
        if all(p in pajar for p in palabras):
            salida.append(f)
    return salida


def resumen(lista=None):
    lista = cargar() if lista is None else lista
    por_cat, por_estado = {}, {}
    for f in lista:
        por_cat[f["categoria"]] = por_cat.get(f["categoria"], 0) + 1
        por_estado[f["estado"]] = por_estado.get(f["estado"], 0) + 1
    lineas = [f"Fuentes en el catálogo: {len(lista)}"]
    lineas += [f"  {CATEGORIAS.get(c, c)}: {n}" for c, n in sorted(por_cat.items(), key=lambda x: -x[1])]
    lineas.append("Estado: " + ", ".join(f"{e} {por_estado.get(e, 0)}" for e in ESTADOS))
    return "\n".join(lineas)


def informe(lista):
    if not lista:
        return "No encontré fuentes con ese pedido. Probá con menos palabras o sin filtros."
    lineas = [f"Fuentes encontradas: {len(lista)}"]
    for f in lista:
        marca = {"verificado": "", "probado": "", "a_verificar": " [A VERIFICAR]"}.get(f["estado"], "")
        lineas.append(f"\n- {f['nombre']} ({f['jurisdiccion']}){marca}")
        lineas.append(f"  {f['sirve_para']}")
        lineas.append(f"  {f['url'] or '(falta la dirección oficial)'}")
        extra = f"  Licencia: {f['licencia']}. Automatizar: {f['automatizar']}."
        if f["nota"]:
            extra += f" {f['nota']}"
        lineas.append(extra)
    lineas.append(f"\n{FIRMA}")
    return "\n".join(lineas)


def a_markdown(lista=None):
    lista = cargar() if lista is None else lista
    partes = [
        "# Fuentes públicas, bibliotecas y programas libres",
        "",
        "Este archivo se arma solo desde `recetas/fuentes_publicas.yaml` con "
        "`python -m abogadomateocano fuentes --markdown`. Para sumar o corregir una fuente, cambiá el .yaml.",
        "",
        "Solo fuentes oficiales, de acceso abierto o de dominio público. Nada de sitios de piratería. "
        "**Automatizar:** *si* = API o datos abiertos; *cuidado* = de a una consulta, con pausa y leyendo sus condiciones; "
        "*no* = captcha, prohíbe robots, pide cuenta o trae datos personales. "
        "**A VERIFICAR** = falta confirmar la dirección o el contenido.",
        "",
        "Desde la PC: `python -m abogadomateocano fuentes caducidad` busca en el catálogo; "
        "`fuentes --libros \"derecho administrativo\"` busca libros que se puedan leer gratis; "
        "`fuentes --oai oai_sedici_unlp --palabras usucapion` busca tesis y artículos.",
        "",
        resumen(lista).replace("\n", "  \n"),
    ]
    for cat, titulo in CATEGORIAS.items():
        grupo = [f for f in lista if f["categoria"] == cat]
        if not grupo:
            continue
        partes += ["", f"## {titulo}", "", "| Fuente | Jurisdicción | Para qué sirve | Licencia | Automatizar | Estado |", "|---|---|---|---|---|---|"]
        for f in sorted(grupo, key=lambda x: (_plano(x["jurisdiccion"]), _plano(x["nombre"]))):
            nombre = f"[{f['nombre']}]({f['url']})" if f["url"] else f"{f['nombre']} (falta dirección)"
            estado = "A VERIFICAR" if f["estado"] == "a_verificar" else f"{f['estado']} {f['fecha']}".strip()
            celdas = [nombre, f["jurisdiccion"], f["sirve_para"], f["licencia"], f["automatizar"], estado]
            partes.append("| " + " | ".join(c.replace("|", "/") for c in celdas) + " |")
    partes += ["", "¿Falta tu provincia o cambió una dirección? Sumala con un Pull Request: dirección oficial, fecha y quién la verificó.", ""]
    return "\n".join(partes)


def _motivo(e):
    """Explica la falla en palabras: certificado, rechazo del sitio, sin respuesta."""
    import ssl
    import urllib.error
    if isinstance(e, urllib.error.HTTPError):
        return f"el sitio respondió {e.code}" + (" (rechaza programas)" if e.code in (401, 403, 429) else "")
    razon = getattr(e, "reason", e)
    if isinstance(razon, ssl.SSLError) or "CERTIFICATE" in str(razon).upper():
        return "certificado del sitio incompleto (el navegador suele abrirlo igual)"
    if isinstance(e, (ConnectionResetError, ConnectionAbortedError)) or isinstance(razon, (ConnectionResetError, ConnectionAbortedError)):
        return "el sitio cortó la conexión (suele rechazar programas)"
    if isinstance(razon, TimeoutError) or "timed out" in str(razon):
        return "no respondió a tiempo"
    return type(e).__name__


def _certificados_del_sistema():
    """Si está la librería truststore, usa los certificados de Windows o macOS (como el navegador)."""
    try:
        import truststore
        truststore.inject_into_ssl()
    except Exception:  # nosec B110 - es opcional
        pass


def _abrir(url, timeout=20):
    _certificados_del_sistema()
    if not url.startswith(("https://", "http://")):
        raise ValueError("Solo direcciones http o https.")
    req = urllib.request.Request(url, headers={"User-Agent": AGENTE})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # nosec B310 - esquema controlado arriba
        return getattr(r, "status", 200), r.read(TOPE_BYTES)


def chequear(lista=None, pausa=1.0, timeout=15, abrir=None):
    """Prueba una por una si las direcciones responden. No baja nada más que el comienzo de cada página."""
    lista = cargar() if lista is None else lista
    abrir = abrir or (lambda u: _abrir(u, timeout))
    resultados = []
    for i, f in enumerate(lista):
        if not f["url"]:
            resultados.append((f["id"], "", "sin dirección"))
            continue
        try:
            codigo, _ = abrir(f["url"])
            resultados.append((f["id"], f["url"], str(codigo)))
        except Exception as e:  # nosec B110 - se informa la falla de cada fuente
            resultados.append((f["id"], f["url"], f"falla: {_motivo(e)}"))
        if pausa and i < len(lista) - 1:
            time.sleep(pausa)
    return resultados


def informe_chequeo(resultados):
    bien = [r for r in resultados if r[2].startswith(("2", "3"))]
    mal = [r for r in resultados if r not in bien]
    lineas = [f"Responden: {len(bien)} de {len(resultados)}"]
    if mal:
        lineas.append("Para revisar (puede ser que el sitio rechace programas o esté caído un rato):")
        lineas += [f"  - {i}: {estado} {url}".rstrip() for i, url, estado in mal]
    lineas.append(FIRMA)
    return "\n".join(lineas)


def libros(consulta, limite=10, abrir=None):
    """Busca en Open Library. Devuelve título, autores, año y si se puede leer gratis."""
    consulta = str(consulta or "").strip()
    if not consulta:
        return []
    campos = "key,title,author_name,first_publish_year,ebook_access,ia,language"
    url = "https://openlibrary.org/search.json?" + urllib.parse.urlencode(
        {"q": consulta, "limit": max(1, min(int(limite), 50)), "fields": campos})
    _, cuerpo = (abrir or _abrir)(url)
    datos = json.loads(cuerpo.decode("utf-8", "replace"))
    salida = []
    for d in datos.get("docs", []):
        acceso = d.get("ebook_access") or "no_ebook"
        ia = (d.get("ia") or [None])[0]
        salida.append({
            "titulo": d.get("title", ""),
            "autores": ", ".join(d.get("author_name") or []),
            "anio": d.get("first_publish_year") or "",
            "acceso": {"public": "lectura libre", "borrowable": "préstamo digital gratis (con cuenta de Open Library)",
                       "printdisabled": "solo para personas con dificultad de lectura"}.get(acceso, "solo ficha"),
            "enlace": f"https://openlibrary.org{d['key']}" if d.get("key") else "",
            "leer": f"https://archive.org/details/{ia}" if ia and acceso == "public" else "",
        })
    return salida


def informe_libros(lista):
    if not lista:
        return "No encontré libros con ese pedido."
    lineas = [f"Libros encontrados: {len(lista)} (Open Library)"]
    for b in lista:
        lineas.append(f"\n- {b['titulo']}" + (f", {b['autores']}" if b["autores"] else "") + (f" ({b['anio']})" if b["anio"] else ""))
        lineas.append(f"  {b['acceso']}: {b['leer'] or b['enlace']}")
    lineas.append("\nAntes de copiar o compartir un libro, mirá su condición. Lo de lectura libre suele ser dominio público.")
    lineas.append(FIRMA)
    return "\n".join(lineas)


NS = {"oai": "http://www.openarchives.org/OAI/2.0/", "dc": "http://purl.org/dc/elements/1.1/"}


def oai(fuente, palabras="", maximo=20, set_oai="", paginas=5, pausa=2.0, abrir=None, lista=None):
    """Busca en un repositorio OAI-PMH (formato Dublin Core). fuente = id del catálogo o dirección.

    Pide de a una página, con pausa, y se queda con los registros que tienen todas las palabras
    en el título, el tema o el resumen. No baja los PDF: devuelve los enlaces.
    """
    base = fuente
    if not str(fuente).startswith(("https://", "http://")):
        elegida = [f for f in (cargar() if lista is None else lista) if f["id"] == fuente]
        if not elegida or elegida[0]["acceso"] != "oai":
            raise ValueError(f"No hay una fuente OAI con id {fuente!r}. Buscalas con: fuentes --categoria doctrina oai")
        base = elegida[0]["url"]
    claves = _plano(palabras).split()
    params = {"verb": "ListRecords", "metadataPrefix": "oai_dc"}
    if set_oai:
        params["set"] = set_oai
    hallados, token = [], None
    for n in range(max(1, int(paginas))):
        q = {"verb": "ListRecords", "resumptionToken": token} if token else params
        _, cuerpo = (abrir or _abrir)(base + "?" + urllib.parse.urlencode(q))
        raiz = ET.fromstring(cuerpo)  # nosec B314 - ver comentario del import
        for reg in raiz.iter(f"{{{NS['oai']}}}record"):
            dc = {}
            for campo in ("title", "creator", "date", "identifier", "subject", "description"):
                dc[campo] = [e.text.strip() for e in reg.iter(f"{{{NS['dc']}}}{campo}") if e.text and e.text.strip()]
            pajar = _plano(" ".join(dc["title"] + dc["subject"] + dc["description"]))
            if claves and not all(c in pajar for c in claves):
                continue
            hallados.append({
                "titulo": (dc["title"] or [""])[0],
                "autores": "; ".join(dc["creator"][:4]),
                "fecha": (dc["date"] or [""])[0],
                "enlaces": [i for i in dc["identifier"] if i.startswith(("http://", "https://"))][:3],
            })
            if len(hallados) >= maximo:
                return hallados
        t = raiz.find(".//oai:resumptionToken", NS)
        token = t.text.strip() if t is not None and t.text and t.text.strip() else None
        if not token:
            break
        if pausa and n < paginas - 1:
            time.sleep(pausa)
    return hallados


def informe_oai(lista):
    if not lista:
        return "No encontré registros con esas palabras en las páginas revisadas. Probá con más páginas (--paginas) u otras palabras."
    lineas = [f"Registros encontrados: {len(lista)}"]
    for r in lista:
        lineas.append(f"\n- {r['titulo']}" + (f" ({r['fecha'][:4]})" if r["fecha"] else ""))
        if r["autores"]:
            lineas.append(f"  {r['autores']}")
        for e in r["enlaces"]:
            lineas.append(f"  {e}")
    lineas.append("\nCitá siempre la fuente y respetá la licencia de cada obra.")
    lineas.append(FIRMA)
    return "\n".join(lineas)
