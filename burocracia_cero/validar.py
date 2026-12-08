"""Controles automáticos: lo que un error humano suele dejar pasar."""

import datetime as _dt
import re

from . import patrones, textos

PESOS_CUIT = [5, 4, 3, 2, 7, 6, 5, 4, 3, 2]


def cuit_valido(cuit):
    digitos = re.sub(r"\D", "", cuit or "")
    if len(digitos) != 11:
        return False
    suma = sum(int(d) * p for d, p in zip(digitos[:10], PESOS_CUIT))
    verificador = 11 - suma % 11
    if verificador == 11:
        verificador = 0
    if verificador == 10:
        return False
    return verificador == int(digitos[10])


def dni_valido(dni):
    digitos = re.sub(r"\D", "", dni or "")
    return 6 <= len(digitos) <= 8


def expediente_valido(numero):
    return bool(patrones.PATRONES["documento_gde"].fullmatch((numero or "").strip()))


def _normalizar(texto):
    texto = (texto or "").lower()
    for a, b in zip("áéíóú", "aeiou"):
        texto = texto.replace(a, b)
    return re.sub(r"[^a-z]+", " ", texto).strip()


def controlar_valor(tipo, valor):
    """Devuelve una lista de alertas para un valor según su tipo de control."""
    if valor in (None, ""):
        return []
    alertas = []
    if tipo == "cuit" and not cuit_valido(valor):
        alertas.append(f"CUIT {valor}: el dígito verificador no coincide")
    elif tipo == "dni" and not dni_valido(valor):
        alertas.append(f"DNI {valor}: cantidad de dígitos rara")
    elif tipo == "expediente" and not expediente_valido(valor):
        alertas.append(f"Expediente {valor}: no tiene el formato del GDE")
    elif tipo == "monto":
        n = textos.monto_a_numero(valor)
        if n is None:
            alertas.append(f"Monto {valor}: no se pudo leer como número")
        elif n <= 0:
            alertas.append(f"Monto {valor}: es cero o negativo")
    elif tipo == "fecha":
        f = textos.leer_fecha(valor)
        if f is None:
            alertas.append(f"Fecha {valor}: no es una fecha válida")
        elif f.year < 1990 or f > _dt.date.today() + _dt.timedelta(days=3 * 365):
            alertas.append(f"Fecha {valor}: año fuera de lo normal")
    return alertas


def revisar_texto(texto):
    """Revisión general de un documento ya escrito (propio o ajeno)."""
    alertas = []
    for c in patrones.buscar("cuit", texto, todos=True):
        if not cuit_valido(c):
            alertas.append(f"CUIT {c}: el dígito verificador no coincide")

    # Huecos sin completar
    for marca in re.findall(r"\{\{[^}]*\}\}|\[COMPLETAR[^\]]*\]|X{4,}|_{6,}|\.{8,}", texto):
        alertas.append(f"Queda un hueco sin completar: {marca[:40]}")

    # Monto en letras contra monto en números: "pesos ... ($ 1.500,00)"
    for m in re.finditer(r"(?i)pesos\s+([a-záéíóúñ\s]+?)(?:\s+con\s+\d{1,2}/100)?\s*\(\s*\$\s*([\d.,]+)\s*\)", texto):
        letras_doc = _normalizar(m.group(1))
        esperado = textos.monto_en_letras(m.group(2))
        if esperado:
            esperado_norm = _normalizar(esperado.replace("PESOS", "").split(" CON ")[0])
            if esperado_norm.replace("un ", "") != letras_doc.replace("un ", ""):
                alertas.append(
                    f"Monto: dice '{m.group(1).strip()}' en letras pero $ {m.group(2)} en números"
                )

    # Fechas imposibles
    for f in patrones.buscar("fecha", texto, todos=True):
        if textos.leer_fecha(f) is None:
            alertas.append(f"Fecha imposible: {f}")

    # Palabras sin tilde
    _, cambios = textos.corregir_acentos(texto)
    vistos = sorted({f"{a} -> {b}" for a, b in cambios})
    if vistos:
        alertas.append("Posibles tildes faltantes: " + ", ".join(vistos[:15]))

    # Dobles espacios y signos repetidos
    if re.search(r"[^\n ]  +[^\n ]", texto):
        alertas.append("Hay espacios dobles dentro de párrafos")
    if re.search(r"([,;:])\1", texto):
        alertas.append("Hay signos de puntuación repetidos (,, o ;;)")
    return alertas
