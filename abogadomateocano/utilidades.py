"""Herramientas chicas de todos los días, sin internet.

- Foliar: numera las fojas de uno o varios PDF (los une en orden) en la esquina superior derecha.
- Unir y separar PDF.
- Antigüedad: años, meses y días entre dos fechas (personal, contratos, plazos de prescripción a mano).
- Vencimientos al calendario: arma un archivo .ics que se abre con Outlook, Google Calendar o el celular.
- Controlar CUIT, CUIL, CBU y DNI (dígito verificador).
"""

import datetime as dt
import io
import os
import re
import uuid

from . import validar


# ---------- PDF ----------

def unir_pdf(rutas, destino):
    from pypdf import PdfReader, PdfWriter
    w = PdfWriter()
    for r in rutas:
        for pag in PdfReader(r).pages:
            w.add_page(pag)
    with open(destino, "wb") as f:
        w.write(f)
    return destino


def separar_pdf(ruta, carpeta, rangos=None):
    """rangos: texto como "1-3,4,5-9". Sin rangos, una página por archivo."""
    from pypdf import PdfReader, PdfWriter
    lector = PdfReader(ruta)
    total = len(lector.pages)
    grupos = []
    if rangos:
        for parte in str(rangos).replace(" ", "").split(","):
            a, _, b = parte.partition("-")
            a, b = int(a), int(b or a)
            if not (1 <= a <= b <= total):
                raise ValueError(f"Rango fuera del documento: {parte} (tiene {total} páginas)")
            grupos.append((a, b))
    else:
        grupos = [(i, i) for i in range(1, total + 1)]
    os.makedirs(carpeta, exist_ok=True)
    base = os.path.splitext(os.path.basename(ruta))[0]
    salida = []
    for a, b in grupos:
        w = PdfWriter()
        for i in range(a - 1, b):
            w.add_page(lector.pages[i])
        destino = os.path.join(carpeta, f"{base}_p{a}-{b}.pdf" if a != b else f"{base}_p{a}.pdf")
        with open(destino, "wb") as f:
            w.write(f)
        salida.append(destino)
    return salida


def _sello(ancho, alto, texto, tam=11):
    from reportlab.pdfgen import canvas
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(ancho, alto))
    c.setFont("Helvetica-Bold", tam)
    c.drawRightString(ancho - 36, alto - 30, texto)
    c.save()
    buf.seek(0)
    from pypdf import PdfReader
    return PdfReader(buf).pages[0]


def foliar(rutas, destino, desde=1, prefijo="Fs. ", solo_impares=False):
    """Une los PDF en orden y numera cada foja. Con solo_impares numera una foja cada dos carillas
    (frente y dorso). Devuelve (destino, primera, última)."""
    from pypdf import PdfReader, PdfWriter
    if isinstance(rutas, str):
        rutas = [rutas]
    w = PdfWriter()
    numero, carilla = desde, 0
    for r in rutas:
        for pag in PdfReader(r).pages:
            nueva = w.add_page(pag)
            if not solo_impares or carilla % 2 == 0:
                ancho, alto = float(nueva.mediabox.width), float(nueva.mediabox.height)
                nueva.merge_page(_sello(ancho, alto, f"{prefijo}{numero}"))
                ultima = numero
                numero += 1
            carilla += 1
    if carilla == 0:
        raise ValueError("No hay páginas para foliar")
    with open(destino, "wb") as f:
        w.write(f)
    return destino, desde, ultima


def word_a_pdf(ruta, carpeta=None):
    """Convierte un Word a PDF con lo que haya en la PC: Microsoft Word (librería docx2pdf) o LibreOffice.
    No usa internet."""
    import shutil
    import subprocess  # nosec B404
    carpeta = carpeta or os.path.dirname(os.path.abspath(ruta))
    destino = os.path.join(carpeta, os.path.splitext(os.path.basename(ruta))[0] + ".pdf")
    try:
        from docx2pdf import convert
        convert(ruta, destino)
        if os.path.exists(destino):
            return destino
    except Exception:  # nosec B110
        pass
    programa = shutil.which("soffice") or shutil.which("libreoffice")
    if not programa:
        for c in (r"C:\Program Files\LibreOffice\program\soffice.exe",
                  r"C:\Program Files (x86)\LibreOffice\program\soffice.exe"):
            if os.path.exists(c):
                programa = c
                break
    if not programa:
        raise ValueError("Para pasar a PDF hace falta Microsoft Word (con 'pip install docx2pdf') o LibreOffice (gratis)")
    subprocess.run([programa, "--headless", "--convert-to", "pdf", "--outdir", carpeta, os.path.abspath(ruta)],
                   check=True, timeout=120, capture_output=True)  # nosec B603
    if not os.path.exists(destino):
        raise ValueError("No se pudo convertir a PDF")
    return destino


def pdf_a_word(ruta, carpeta=None, ocr=True):
    """Pasa un PDF a un Word editable. Si el PDF es un escaneo, lee el texto con OCR (Tesseract, si está instalado).
    Devuelve (ruta del .docx, cantidad de páginas, páginas leídas con OCR, páginas sin texto).
    El Word queda con el texto de cada página; no copia el diseño original (columnas, sellos, firmas).
    Todo pasa en esta PC, sin internet."""
    import docx
    from . import extraer
    carpeta = carpeta or os.path.dirname(os.path.abspath(ruta))
    destino = os.path.join(carpeta, os.path.splitext(os.path.basename(ruta))[0] + " (editable).docx")
    paginas = extraer.leer(ruta, usar_ocr=ocr)
    doc = docx.Document()
    doc.core_properties.author = ""
    ocr_n, vacias = 0, []
    for i, pag in enumerate(paginas):
        if i:
            doc.add_page_break()
        texto = (pag.texto or "").strip()
        if not texto:
            vacias.append(pag.numero)
            doc.add_paragraph("[Página sin texto legible: revisala a mano]")
            continue
        if pag.ocr:
            ocr_n += 1
        for bloque in re.split(r"\n\s*\n", texto):
            linea = " ".join(x.strip() for x in bloque.splitlines() if x.strip())
            if linea:
                doc.add_paragraph(linea)
    doc.save(destino)
    return destino, len(paginas), ocr_n, vacias


# ---------- Fechas ----------

def _sumar_meses(fecha, meses):
    import calendar
    m = fecha.month - 1 + meses
    anio, mes = fecha.year + m // 12, m % 12 + 1
    return dt.date(anio, mes, min(fecha.day, calendar.monthrange(anio, mes)[1]))


def antiguedad(desde, hasta=None):
    """Años, meses y días completos entre dos fechas, y los días corridos."""
    hasta = hasta or dt.date.today()
    if hasta < desde:
        desde, hasta = hasta, desde
    total = (hasta.year - desde.year) * 12 + hasta.month - desde.month
    if _sumar_meses(desde, total) > hasta:
        total -= 1
    dias = (hasta - _sumar_meses(desde, total)).days
    return {"anios": total // 12, "meses": total % 12, "dias": dias, "corridos": (hasta - desde).days}


def texto_antiguedad(desde, hasta=None):
    a = antiguedad(desde, hasta)
    partes = [f"{a['anios']} año{'s' if a['anios'] != 1 else ''}", f"{a['meses']} mes{'es' if a['meses'] != 1 else ''}",
              f"{a['dias']} día{'s' if a['dias'] != 1 else ''}"]
    return f"{', '.join(partes)} ({a['corridos']} días corridos)"


def _ics_texto(t):
    t = str(t).replace("\\", "\\\\")
    for c in ";,":
        t = t.replace(c, "\\" + c)
    return t.replace("\n", "\\n")


def vencimientos_ics(eventos, destino, aviso_dias=2):
    """eventos: lista de (fecha, título, detalle). Arma un .ics con aviso unos días antes."""
    ahora = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lineas = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//abogadomateocano//vencimientos//ES", "CALSCALE:GREGORIAN"]
    for fecha, titulo, detalle in eventos:
        lineas += ["BEGIN:VEVENT", f"UID:{uuid.uuid4()}@abogadomateocano", f"DTSTAMP:{ahora}",
                   f"DTSTART;VALUE=DATE:{fecha:%Y%m%d}", f"DTEND;VALUE=DATE:{fecha + dt.timedelta(days=1):%Y%m%d}",
                   f"SUMMARY:{_ics_texto(titulo)}", f"DESCRIPTION:{_ics_texto(detalle or '')}",
                   "BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{_ics_texto(titulo)}",
                   f"TRIGGER:-P{int(aviso_dias)}D", "END:VALARM", "END:VEVENT"]
    lineas.append("END:VCALENDAR")
    with open(destino, "w", encoding="utf-8", newline="") as f:
        f.write("\r\n".join(lineas) + "\r\n")
    return destino


def leer_vencimientos(ruta):
    """Planilla .xlsx o .csv con columnas fecha, titulo y (opcional) detalle."""
    from . import lote, plazos
    filas = lote.leer_planilla(ruta)
    eventos = []
    for f in filas:
        claves = {k.lower().strip(): v for k, v in f.items() if k}
        fecha = claves.get("fecha") or claves.get("vencimiento")
        if not fecha:
            continue
        if not isinstance(fecha, dt.date):
            fecha = plazos.leer_fecha(fecha)
        elif isinstance(fecha, dt.datetime):
            fecha = fecha.date()
        eventos.append((fecha, claves.get("titulo") or claves.get("expediente") or "Vencimiento",
                        claves.get("detalle") or ""))
    return eventos


# ---------- Datos ----------

def controlar_dato(valor):
    """Reconoce si es CUIT/CUIL, CBU o DNI y dice si el número es válido."""
    solo = "".join(c for c in str(valor) if c.isdigit())
    if len(solo) == 11:
        return f"CUIT/CUIL {valor}: {'válido' if validar.cuit_valido(solo) else 'NO válido (dígito verificador)'}"
    if len(solo) == 22:
        return f"CBU {valor}: {'válido' if validar.cbu_valido(solo) else 'NO válido (dígito verificador)'}"
    if 7 <= len(solo) <= 8:
        return f"DNI {valor}: {'formato válido' if validar.dni_valido(solo) else 'formato NO válido'}"
    return f"{valor}: no parece CUIT (11 números), CBU (22) ni DNI (7 u 8)."
