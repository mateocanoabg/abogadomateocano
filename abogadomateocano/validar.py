"""Controles automáticos: lo que un error humano suele dejar pasar."""

import datetime as _dt
import difflib
import os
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


def cbu_valido(cbu):
    """Controla los dos dígitos verificadores de un CBU de 22 dígitos."""
    d = re.sub(r"\D", "", cbu or "")
    if len(d) != 22:
        return False

    def _ok(bloque, pesos):
        suma = sum(int(x) * p for x, p in zip(bloque[:-1], pesos))
        return (10 - suma % 10) % 10 == int(bloque[-1])

    return _ok(d[:8], [7, 1, 3, 9, 7, 1, 3]) and _ok(d[8:], [3, 9, 7, 1, 3, 9, 7, 1, 3, 9, 7, 1, 3])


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
    elif tipo == "cbu" and not cbu_valido(valor):
        alertas.append(f"CBU {valor}: los dígitos verificadores no coinciden")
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
        alertas.append("Queda un hueco sin completar: " + (marca if len(marca) <= 120 else marca[:117] + "..."))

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
    alertas.extend(revisar_coherencia(texto))
    return alertas


DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
ORDINALES = ["primera", "segunda", "tercera", "cuarta", "quinta", "sexta", "séptima", "octava",
             "novena", "décima", "undécima", "duodécima", "decimotercera", "decimocuarta",
             "decimoquinta", "decimosexta", "decimoséptima", "decimoctava", "decimonovena",
             "vigésima"]
GRUPOS_DENOMINACION = [
    ["concesionario", "concesionaria", "adjudicatario", "adjudicataria", "adjudicado", "adjudicada",
     "permisionario", "permisionaria", "contratista", "proveedor", "proveedora"],
    ["locador", "locadora", "prestador", "prestadora", "locatario de servicios"],
    ["comodatario", "comodataria", "tenedor", "tenedora", "ocupante"],
]
NATURALEZAS = ["locación", "comodato", "concesión", "tenencia precaria", "permiso de uso"]


def _citas(ruta=None):
    for c in (ruta, os.path.join(os.getcwd(), "recetas", "citas.yaml"),
              os.path.join(os.path.dirname(__file__), "..", "recetas", "citas.yaml")):
        if c and os.path.exists(c):
            import yaml
            with open(c, encoding="utf-8") as f:
                return yaml.safe_load(f) or []
    return []


def revisar_coherencia(texto):
    """Controles de coherencia interna sacados de errores reales frecuentes."""
    alertas = []
    bajo = (texto or "").lower()

    # Día de la semana contra la fecha
    for m in re.finditer(r"(?i)\b(lunes|martes|mi[eé]rcoles|jueves|viernes|s[aá]bado|domingo)\s*,?\s*"
                         r"(\d{1,2}\s+de\s+[a-záéíóú]+\s+de(?:l)?\s+\d{4}|\d{1,2}/\d{1,2}/\d{2,4})", texto):
        fecha = textos.leer_fecha(m.group(2))
        dia = m.group(1).lower().replace("miercoles", "miércoles").replace("sabado", "sábado")
        if fecha and DIAS[fecha.weekday()] != dia:
            alertas.append(f"'{m.group(0)}': esa fecha cae {DIAS[fecha.weekday()]}")

    # Horario después de medianoche sin aclarar el día
    for m in re.finditer(r"(?i)\b(?:a\s+las\s+)?(0?[0-4])[:.](\d{2})\s*(?:hs|horas|h)\b", texto):
        contexto = bajo[max(0, m.start() - 80): m.end() + 80]
        if not re.search(r"madrugada|del d[ií]a|siguiente", contexto):
            alertas.append(f"Horario {m.group(0)}: cruza la medianoche, aclarar de qué día")

    # CBU con dígito verificador mal
    for c in patrones.buscar("cbu", texto, todos=True):
        if not cbu_valido(c):
            alertas.append(f"CBU {c}: los dígitos verificadores no coinciden")

    # La misma parte nombrada de varias maneras
    for grupo in GRUPOS_DENOMINACION:
        usados = sorted({g for g in grupo if re.search(rf"\b{g}\b", bajo)})
        if len(usados) > 1:
            alertas.append("Una parte aparece con varios nombres: " + ", ".join(usados))

    # Naturaleza jurídica mezclada
    naturalezas = [n for n in NATURALEZAS if n in bajo]
    if len(naturalezas) > 1:
        alertas.append("Mezcla de figuras jurídicas en el mismo texto: " + ", ".join(naturalezas))

    # Remisiones a cláusulas que no existen
    definidas = set()
    for m in re.finditer(r"(?im)^\s*(?:cl[aá]usula|art[ií]culo)\s+(\d{1,2}|[a-zéí]+)\b", texto):
        v = m.group(1).lower()
        definidas.add(int(v) if v.isdigit() else (ORDINALES.index(v) + 1 if v in ORDINALES else 0))
    for m in re.finditer(r"(?i)\b[^\n]{0,1}cl[aá]usula\s+(\d{1,2})\b", texto):
        n = int(m.group(1))
        if definidas and n > max(definidas):
            alertas.append(f"Remite a la cláusula {n}, que no existe (la última es la {max(definidas)})")

    # Anexos citados (verificar que estén adjuntos)
    anexos = sorted(set(re.findall(r"(?i)\banexo\s+([IVX]{1,4}|[A-Z]|\d{1,2})\b", texto)))
    if anexos:
        alertas.append("Cita anexos (verificar que estén adjuntos y firmados): " + ", ".join(anexos))

    # Cláusulas o párrafos casi iguales
    parrafos = [p.strip() for p in texto.split("\n") if len(p.strip()) > 80]
    for i in range(len(parrafos)):
        for j in range(i + 1, min(len(parrafos), i + 60)):
            r = difflib.SequenceMatcher(None, parrafos[i], parrafos[j]).quick_ratio()
            if r > 0.9 and difflib.SequenceMatcher(None, parrafos[i], parrafos[j]).ratio() > 0.9:
                alertas.append(f"Párrafos casi repetidos: '{parrafos[i][:50]}...'")

    # Años de evento, edición o ejercicio distintos en el mismo documento
    anios = set(re.findall(r"(?i)(?:edici[oó]n|temporada|ejercicio|evento|a[ñn]o)\s+(20\d{2})", texto))
    if len(anios) > 1:
        alertas.append("Aparecen años distintos de evento o ejercicio: " + ", ".join(sorted(anios)))

    # Cuotas que no suman el total
    for m in re.finditer(r"(?i)(\d{1,2})\s+cuotas[^$]{0,40}?de\s+(\$\s?[\d.,]+)", texto):
        cuota = textos.monto_a_numero(m.group(2))
        if not cuota:
            continue
        total = int(m.group(1)) * cuota
        montos = [textos.monto_a_numero(x) for x in patrones.buscar("monto", texto, todos=True)]
        if not any(x and abs(x - total) < 1 for x in montos):
            alertas.append(f"{m.group(1)} cuotas de {m.group(2)} suman {textos.formatear_monto(total)}, "
                           "que no aparece como total")

    # Citas y nombres que suelen estar mal
    for c in _citas():
        if re.search(c["buscar"], texto, flags=re.I):
            alertas.append("Cita: " + c["aviso"])
    return alertas
