"""Patrones para encontrar datos típicos de un expediente argentino.

Cada patrón tiene un nombre corto que se usa en las recetas (campo "buscar").
Para sumar uno nuevo alcanza con agregarlo al diccionario PATRONES.
"""

import re

# Número de documento o expediente del GDE.
# Ejemplos: EX-2026-00001234- -XXX-ABCD, IF-2026-00001234-XXX-ABCD
_GDE = r"\b[A-Z]{2,6}-\d{4}-\d{6,8}-\s*(?:-\s*)?[A-Z]{2,6}-[A-Z0-9#]{2,20}\b"

PATRONES = {
    "expediente_gde": re.compile(r"\bEX-\d{4}-\d{6,8}-\s*(?:-\s*)?[A-Z]{2,6}-[A-Z0-9#]{2,20}\b"),
    "documento_gde": re.compile(_GDE),
    "numero_gde_corto": re.compile(r"\b[A-Z]{2,6}-\d{4}-\d{6,8}\b"),
    "cuit": re.compile(r"\b(?:20|23|24|25|26|27|30|33|34)[-\s.]?\d{8}[-\s.]?\d\b"),
    "dni": re.compile(r"(?i)\b(?:D\.?N\.?I\.?|documento)\s*(?:N[°º.o]*\s*)?:?\s*(\d{1,2}\.?\d{3}\.?\d{3})\b"),
    "monto": re.compile(r"\$\s?\d{1,3}(?:\.\d{3})*(?:,\d{1,2})?|\$\s?\d+(?:,\d{1,2})?"),
    "fecha": re.compile(r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b"),
    "fecha_larga": re.compile(
        r"(?i)\b\d{1,2}\s+de\s+(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|"
        r"septiembre|setiembre|octubre|noviembre|diciembre)\s+de(?:l)?\s+\d{4}\b"
    ),
    "email": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
    "orden": re.compile(r"(?i)\ba\s+orden\s+(\d{1,4})\b"),
    "cbu": re.compile(r"\b\d{22}\b"),
}


def buscar(nombre, texto, todos=False):
    """Devuelve el primer resultado del patrón (o todos, sin repetir)."""
    patron = PATRONES.get(nombre)
    if patron is None:
        raise KeyError(f"No existe el patrón '{nombre}'. Disponibles: {', '.join(PATRONES)}")
    resultados = []
    for m in patron.finditer(texto or ""):
        valor = (m.group(1) if m.groups() else m.group(0)).strip()
        valor = re.sub(r"\s+", " ", valor)
        if valor not in resultados:
            resultados.append(valor)
    if todos:
        return resultados
    return resultados[0] if resultados else None


def buscar_regex(expresion, texto):
    """Busca con una expresión propia de la receta. Si tiene grupo, devuelve el grupo 1."""
    m = re.search(expresion, texto or "", flags=re.MULTILINE)
    if not m:
        return None
    valor = m.group(1) if m.groups() else m.group(0)
    return re.sub(r"\s+", " ", valor).strip()
