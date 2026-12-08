"""Funciones del asistente de chat (las usan el panel de PC y la versión que corre en el navegador).

Son reglas fijas: no hay IA abierta que pueda ser desviada con un texto.
"""
from . import anonimizar, contratos, plazos, utilidades, validar


def plazo(fecha, dias):
    try:
        t = plazos.informe(plazos.leer_fecha(fecha), int(dias))
    except Exception:
        return {"error": "Revisá la fecha (DD/MM/AAAA) y los días."}
    t = "\n".join(l for l in t.splitlines() if not l.startswith("Quedan"))
    return {"texto": t}


def dato(valor):
    partes = [x for x in valor.split() if x.strip()]
    return {"lineas": [utilidades.controlar_dato(x) for x in partes][:20]}


def revisar(texto, tipo=""):
    out = {"alertas": validar.revisar_texto(texto)}
    if tipo:
        try:
            out["contrato"] = contratos.revisar_contrato(texto, tipo)
        except KeyError:
            pass
    return out


def tapar(texto):
    return {"texto": anonimizar.tapar_texto(texto)[0]}
