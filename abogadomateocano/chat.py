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


# ---------------- herramientas para pymes (las usa el chat del panel) ----------------
_CORTOS = [("cheque", "Cheque"), ("pagare", "Pagaré"), ("facturas", "Factura"), ("periodicos", "Alquiler, expensas o cuotas"),
           ("reclamo general", "Otro reclamo"), ("danos", "Daños")]


def prescripcion_lista():
    from . import pyme
    out = []
    for i, c in enumerate(pyme.catalogo(), 1):
        corto = next((t for k, t in _CORTOS if k in c["tema"].lower()), None)
        out.append({"n": i, "tema": c["tema"], "corto": corto or c["tema"], "comun": bool(corto)})
    return out


def prescripcion(n, fecha):
    from . import pyme
    from .plazos import leer_fecha
    try:
        r = pyme.prescripcion(int(n), leer_fecha(fecha))
    except ValueError as e:
        return {"error": str(e)}
    return {"texto": pyme.informe_prescripcion(r), "estado": r["estado"], "vence": r["vence"].strftime("%d/%m/%Y") if r["vence"] else ""}


def clausulas(texto):
    from . import pyme
    h = pyme.clausulas(texto)
    return {"n": len(h), "texto": pyme.informe_clausulas(h)}


def cobro(papeles):
    from . import pyme
    r = pyme.cobro([p for p in (papeles or "").split(",") if p])
    return {"nivel": r["nivel"], "texto": pyme.informe_cobro(r)}


def carta(fecha, plazo):
    from . import pyme
    from .plazos import leer_fecha
    try:
        r = pyme.respuesta_cd(leer_fecha(fecha), plazo)
    except ValueError as e:
        return {"error": str(e)}
    limite = min(x for x in (r.get("corrido"), r.get("habil")) if x)
    return {"limite": limite.strftime("%d/%m/%Y"), "texto": pyme.informe_respuesta_cd(r)}


def datos(si, no):
    from . import pyme
    resp = {k: True for k in (si or "").split(",") if k}
    resp.update({k: False for k in (no or "").split(",") if k})
    return {"texto": pyme.informe_datos_personales(pyme.datos_personales(resp))}
