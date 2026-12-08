"""Ayudas de texto: montos en letras, fechas largas, mayúsculas y acentos."""

import datetime as _dt
import re

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]

# Palabras que en los expedientes aparecen seguido sin tilde.
# Se corrigen solo como palabra completa y respetando mayúsculas.
ACENTOS = {
    "resolucion": "resolución", "resoluciones": "resoluciones",
    "articulo": "artículo", "numero": "número",
    "razon": "razón", "direccion": "dirección", "administracion": "administración",
    "contratacion": "contratación", "adjudicacion": "adjudicación",
    "locacion": "locación", "rescision": "rescisión",
    "informacion": "información", "comision": "comisión", "gestion": "gestión",
    "intervencion": "intervención", "aprobacion": "aprobación",
    "autorizacion": "autorización", "obligacion": "obligación",
    "disposicion": "disposición", "certificacion": "certificación",
    "documentacion": "documentación", "subsecretaria": "subsecretaría",
    "jurisdiccion": "jurisdicción",
    "vision": "visión", "ejecucion": "ejecución", "via": "vía",
    "publico": "público", "juridico": "jurídico", "juridica": "jurídica", "tecnico": "técnico",
    "tecnica": "técnica", "economico": "económico", "economica": "económica",
    "codigo": "código", "organico": "orgánico", "tambien": "también",
    "dias": "días", "dia": "día",}


def corregir_acentos(texto):
    """Agrega tildes a palabras administrativas comunes. Devuelve (texto, cambios)."""
    cambios = []

    def _reemplazo(m):
        palabra = m.group(0)
        correcta = ACENTOS.get(palabra.lower())
        if not correcta and len(palabra) > 5 and palabra.lower().endswith("cion"):
            # Toda palabra terminada en -cion lleva tilde: resolución, imputación
            correcta = palabra.lower()[:-4] + "ción"
        if not correcta or palabra.lower() == correcta:
            return palabra
        if palabra.isupper():
            correcta = correcta.upper()
        elif palabra[0].isupper():
            correcta = correcta[0].upper() + correcta[1:]
        cambios.append((palabra, correcta))
        return correcta

    nuevo = re.sub(r"\b[A-Za-zÁÉÍÓÚáéíóúÑñ]+\b", _reemplazo, texto or "")
    return nuevo, cambios


def monto_a_numero(texto):
    """'$ 1.234.567,89' -> 1234567.89"""
    if texto is None:
        return None
    limpio = re.sub(r"[^\d,.]", "", str(texto))
    if not limpio:
        return None
    if "," in limpio:
        limpio = limpio.replace(".", "").replace(",", ".")
    elif limpio.count(".") > 1 or re.search(r"\.\d{3}$", limpio):
        limpio = limpio.replace(".", "")
    try:
        return float(limpio)
    except ValueError:
        return None


def formatear_monto(numero):
    """1234567.8 -> '$ 1.234.567,80'"""
    entero, dec = f"{numero:,.2f}".split(".")
    return "$ " + entero.replace(",", ".") + "," + dec


def monto_en_letras(valor):
    """1500.5 -> 'PESOS UN MIL QUINIENTOS CON 50/100'"""
    numero = valor if isinstance(valor, (int, float)) else monto_a_numero(valor)
    if numero is None:
        return None
    try:
        from num2words import num2words
    except ImportError:  # sin la librería no se inventa nada
        return None
    entero = int(numero)
    centavos = int(round((numero - entero) * 100))
    letras = num2words(entero, lang="es")
    letras = re.sub(r"^mil\b", "un mil", letras)
    letras = re.sub(r"\buno$", "un", letras)
    return f"PESOS {letras.upper()} CON {centavos:02d}/100"


def fecha_larga(fecha=None):
    """date -> '7 de diciembre de 2026'"""
    fecha = fecha or _dt.date.today()
    return f"{fecha.day} de {MESES[fecha.month - 1]} de {fecha.year}"


def leer_fecha(texto):
    """'07/12/2026' o '7 de diciembre de 2026' -> date (o None)."""
    if not texto:
        return None
    m = re.search(r"(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})", texto)
    if m:
        d, mes, a = (int(x) for x in m.groups())
        a = a + 2000 if a < 100 else a
        try:
            return _dt.date(a, mes, d)
        except ValueError:
            return None
    m = re.search(r"(?i)(\d{1,2})\s+de\s+([a-z]+)\s+de(?:l)?\s+(\d{4})", texto)
    if m:
        nombre = m.group(2).lower().replace("setiembre", "septiembre")
        if nombre in MESES:
            try:
                return _dt.date(int(m.group(3)), MESES.index(nombre) + 1, int(m.group(1)))
            except ValueError:
                return None
    return None


def celda_csv(valor):
    """Evita que una planilla abierta en Excel ejecute fórmulas que vinieron dentro de un documento."""
    s = "" if valor is None else str(valor)
    return "'" + s if s[:1] in ("=", "+", "-", "@", "\t", "\r") else s
