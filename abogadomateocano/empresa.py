"""Herramientas para pymes, empresas medianas y grandes, sin IA y sin internet.

Todas siguen el mismo camino: fecha de inicio + plazo -> fecha límite -> días que faltan ->
estado (semáforo) -> qué hacer. Usan el mismo calendario con feriados que los plazos.

- vencimientos: contratos con proveedores y clientes, alquileres, pólizas, NDA, habilitaciones,
  documentación del personal y cualquier cosa que venza. Avisa la fecha límite para avisar la
  no renovación cuando hay renovación automática.
- recurrentes: obligaciones que se repiten (mensual, anual, cada N días) corridas a día hábil.
- alquiler: próximos ajustes y monto con el índice que cargue el usuario.
- poder: si un apoderado puede firmar un acto, por un monto, en una fecha.
- intereses: interés simple por tramos con la tabla de tasas que cargue el usuario.
- juicios: contingencias de la empresa, causas sin movimiento y próximas actuaciones.
- checklist: control de un contrato antes de firmar contra la política de la empresa.
- societario: fechas de asamblea y de mandatos con los plazos que fije el estatuto.
- actas: actas sin firmar o sin transcribir y libros con pocas hojas.

El programa no trae tasas, índices ni topes: los carga el usuario. Lo laboral (liquidaciones,
vacaciones, indemnizaciones) queda afuera hasta cotejar la reforma con el texto oficial.
"""

import csv
import datetime as dt
import os
import re

from . import plazos, textos

ALIAS = {
    "nombre": ("contraparte", "nombre", "titular", "empleado", "bien", "proveedor", "cliente", "inmueble", "objeto"),
    "tipo": ("tipo", "documento", "tipo de contrato", "tipo_contrato", "categoria", "categoría"),
    "inicio": ("inicio", "desde", "emision", "emisión", "fecha_inicio", "firma", "fecha de inicio", "otorgamiento"),
    "fin": ("fin", "hasta", "vencimiento", "fecha_fin", "vence", "fecha de fin", "fecha de vencimiento"),
    "meses": ("duracion_meses", "meses", "duracion", "duración", "plazo_meses"),
    "preaviso": ("preaviso", "preaviso_dias", "aviso_dias", "dias de preaviso", "días de preaviso"),
    "renovacion": ("renovacion", "renovación", "renovacion_automatica", "renovación automática", "renueva"),
    "responsable": ("responsable", "a cargo", "encargado"),
    "unidad": ("unidad", "area", "área", "sucursal", "empresa", "sociedad"),
    "monto": ("monto", "importe", "prima", "precio", "valor"),
    "moneda": ("moneda",),
}

SI = ("si", "sí", "s", "x", "1", "true", "verdadero", "yes")


def _campo(fila, nombre, alias=ALIAS):
    claves = alias[nombre]
    for k, v in fila.items():
        if str(k).strip().lower() in claves:
            return v
    return None


def _texto(v):
    return "" if v is None else str(v).strip()


def _fecha(v):
    if v in (None, ""):
        return None
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    return textos.leer_fecha(str(v))


def _numero(v):
    if v in (None, ""):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(textos.monto_a_numero(str(v)))
    except (ValueError, TypeError):
        s = re.sub(r"[^\d,.\-]", "", str(v))
        if s.count(",") == 1 and s.count(".") >= 1:
            s = s.replace(".", "").replace(",", ".")
        elif s.count(",") == 1:
            s = s.replace(",", ".")
        try:
            return float(s)
        except ValueError:
            return None


def _si(v):
    return _texto(v).lower() in SI


def sumar_meses(f, meses):
    m = f.month - 1 + meses
    a, m = f.year + m // 12, m % 12 + 1
    ultimo = [31, 29 if a % 4 == 0 and (a % 100 or a % 400 == 0) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]
    return dt.date(a, m, min(f.day, ultimo))


def habil_anterior(f, cal):
    while not cal.es_habil(f):
        f -= dt.timedelta(days=1)
    return f


def habil_siguiente(f, cal):
    while not cal.es_habil(f):
        f += dt.timedelta(days=1)
    return f


def _fmt(f):
    return f"{f:%d/%m/%Y}" if f else "-"


def _monto(n):
    return textos.formatear_monto(n)[2:] if n is not None else "-"


def _sin_tildes(t):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", str(t or "").lower().strip()) if unicodedata.category(c) != "Mn")


# ------------------------------------------------------------------ 1. vencimientos

PLANILLA_EJEMPLO = 'contraparte,tipo,inicio,fin,renovacion,preaviso,responsable,monto\nProveedor Ficticio SA,Suministro,01/01/2025,31/12/2026,si,60,Compras,1200000\nInmobiliaria Modelo,Alquiler oficina,01/03/2024,28/02/2027,no,,Administración,850000\nSeguros Ejemplo,Póliza flota,15/01/2026,15/01/2027,si,30,Gerencia,3400000\nCliente Demo SRL,Servicios,01/06/2025,15/12/2026,no,,Comercial,5000000\nHabilitación municipal,Habilitación,01/01/2020,10/12/2026,no,,Legales,0\n'

ORDEN_ESTADO = ("Vencido", "Aviso vencido", "Crítico", "Alerta", "Vigente", "Sin datos")


def vencimientos(filas, hoy=None, cal=None, critico=15, alerta=45):
    """Semáforo de todo lo que vence. Devuelve {"items": [...], "total": n}.

    Cada item: nombre, tipo, unidad, responsable, monto, moneda, fin, limite_aviso, dias_fin,
    dias_aviso, renovacion, estado y accion. El límite para avisar se corre al día hábil anterior."""
    hoy = hoy or dt.date.today()
    cal = cal or plazos.Calendario()
    items = []
    for fila in filas:
        nombre = _texto(_campo(fila, "nombre"))
        tipo = _texto(_campo(fila, "tipo"))
        if not nombre and not tipo:
            continue
        it = {"nombre": nombre or "(sin nombre)", "tipo": tipo, "unidad": _texto(_campo(fila, "unidad")),
              "responsable": _texto(_campo(fila, "responsable")), "monto": _numero(_campo(fila, "monto")),
              "moneda": _texto(_campo(fila, "moneda")) or "$", "renovacion": _si(_campo(fila, "renovacion")),
              "fin": None, "limite_aviso": None, "dias_fin": None, "dias_aviso": None}
        try:
            fin = _fecha(_campo(fila, "fin"))
            inicio = _fecha(_campo(fila, "inicio"))
        except ValueError:
            fin = inicio = None
        meses = _numero(_campo(fila, "meses"))
        if fin is None and inicio and meses:
            fin = sumar_meses(inicio, int(meses)) - dt.timedelta(days=1)
        if fin is None:
            it.update(estado="Sin datos", accion="Cargar la fecha de vencimiento (o inicio y meses de duración)")
            items.append(it)
            continue
        preaviso = int(_numero(_campo(fila, "preaviso")) or 0)
        limite = habil_anterior(fin - dt.timedelta(days=preaviso), cal) if preaviso else None
        it.update(fin=fin, limite_aviso=limite, dias_fin=(fin - hoy).days,
                  dias_aviso=(limite - hoy).days if limite else None)
        clave = it["dias_aviso"] if limite and it["dias_aviso"] >= 0 else it["dias_fin"]
        if it["dias_fin"] < 0:
            estado = "Vencido"
            accion = "Venció el " + _fmt(fin) + ": renovar, dar de baja o archivar"
            if it["renovacion"]:
                accion = "Venció el " + _fmt(fin) + " con renovación automática: confirmar si se renovó y por cuánto"
        elif limite and it["dias_aviso"] < 0:
            estado = "Aviso vencido"
            accion = (f"Pasó el plazo para avisar ({_fmt(limite)}): si no se avisó, " +
                      ("probablemente se renueve solo" if it["renovacion"] else "revisar qué dice el contrato"))
        else:
            estado = "Crítico" if clave <= critico else "Alerta" if clave <= alerta else "Vigente"
            if limite and it["renovacion"]:
                accion = f"Si no quiere renovar, avisar antes del {_fmt(limite)}"
            elif limite:
                accion = f"Avisar o renegociar antes del {_fmt(limite)}"
            else:
                accion = f"Renovar antes del {_fmt(fin)}"
            if estado == "Vigente":
                accion = "Nada por ahora (" + accion[0].lower() + accion[1:] + ")"
        it.update(estado=estado, accion=accion)
        items.append(it)
    items.sort(key=lambda i: (ORDEN_ESTADO.index(i["estado"]),
                              i["dias_aviso"] if i["dias_aviso"] is not None and i["dias_aviso"] >= 0 else (i["dias_fin"] if i["dias_fin"] is not None else 99999)))
    return {"items": items, "total": len(items), "hoy": hoy, "critico": critico, "alerta": alerta}


def informe_vencimientos(res):
    items = res["items"]
    if not items:
        return "La planilla no tiene filas con nombre o tipo."
    cuenta = {e: sum(1 for i in items if i["estado"] == e) for e in ORDEN_ESTADO}
    lineas = [f"Vencimientos al {_fmt(res['hoy'])}: {res['total']} filas. " +
              ", ".join(f"{e}: {n}" for e, n in cuenta.items() if n),
              f"(Crítico: {res['critico']} días o menos; Alerta: {res['alerta']} días o menos.)", ""]
    for e in ORDEN_ESTADO:
        grupo = [i for i in items if i["estado"] == e]
        if not grupo or e == "Vigente":
            continue
        lineas.append(e.upper())
        for i in grupo:
            extra = " | ".join(x for x in (i["tipo"], i["unidad"], i["responsable"]) if x)
            vence = f"vence {_fmt(i['fin'])}. " if i["fin"] else ""
            lineas.append(f"- {i['nombre']}" + (f" ({extra})" if extra else "") + f": {vence}{i['accion']}")
        lineas.append("")
    if cuenta["Vigente"]:
        lineas.append(f"Vigentes sin urgencia: {cuenta['Vigente']}.")
    expo = {}
    for i in items:
        if i["estado"] in ("Vencido", "Aviso vencido", "Crítico") and i["monto"]:
            expo[i["moneda"]] = expo.get(i["moneda"], 0) + i["monto"]
    if expo:
        lineas.append("Montos de lo vencido o crítico: " + "; ".join(f"{m} {_monto(v)}" for m, v in expo.items()) +
                      f" (sobre {sum(1 for i in items if i['estado'] in ('Vencido', 'Aviso vencido', 'Crítico') and i['monto'])} filas con monto).")
    unidades = sorted({i["unidad"] for i in items if i["unidad"]})
    if len(unidades) > 1:
        lineas.append("Por unidad:")
        for u in unidades:
            g = [i for i in items if i["unidad"] == u]
            lineas.append(f"- {u}: {len(g)} filas, " + ", ".join(
                f"{e}: {sum(1 for i in g if i['estado'] == e)}" for e in ORDEN_ESTADO if any(i['estado'] == e for i in g)))
    return "\n".join(lineas).rstrip()


def guardar_vencimientos_csv(res, destino):
    with open(destino, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["estado", "nombre", "tipo", "unidad", "responsable", "vence", "limite_aviso", "dias_que_faltan",
                    "renovacion_automatica", "monto", "moneda", "accion"])
        for i in res["items"]:
            w.writerow([i["estado"], textos.celda_csv(i["nombre"]), textos.celda_csv(i["tipo"]), textos.celda_csv(i["unidad"]),
                        textos.celda_csv(i["responsable"]), _fmt(i["fin"]), _fmt(i["limite_aviso"]),
                        "" if i["dias_fin"] is None else i["dias_fin"], "sí" if i["renovacion"] else "no",
                        "" if i["monto"] is None else i["monto"], i["moneda"], textos.celda_csv(i["accion"])])
    return destino


def leer_varias(rutas, leer):
    """Junta varias planillas; si una fila no trae unidad, usa el nombre del archivo (tablero multi-empresa)."""
    filas = []
    for r in rutas:
        base = os.path.splitext(os.path.basename(r))[0]
        for f in leer(r):
            if not _texto(_campo(f, "unidad")):
                f = dict(f, unidad=base)
            filas.append(f)
    return filas


# ------------------------------------------------------------------ 2. obligaciones recurrentes

def recurrentes(reglas, desde, hasta, cal=None):
    """reglas: filas con nombre, frecuencia (mensual, anual, semanal, cada N dias), dia, mes,
    corrimiento (anterior o siguiente) y responsable. Devuelve lista ordenada de vencimientos."""
    cal = cal or plazos.Calendario()
    salida = []
    for r in reglas:
        nombre = _texto(r.get("nombre") or r.get("obligacion") or r.get("obligación"))
        frec = _texto(r.get("frecuencia")).lower()
        if not nombre or not frec:
            continue
        dia = int(_numero(r.get("dia") or r.get("día")) or 1)
        mes = int(_numero(r.get("mes")) or 1)
        corr = _texto(r.get("corrimiento")).lower() or "siguiente"
        resp = _texto(r.get("responsable"))
        fechas = []
        if frec.startswith("mensual"):
            f = dt.date(desde.year, desde.month, 1)
            while f <= hasta:
                fechas.append(sumar_meses(f, 0).replace(day=min(dia, (sumar_meses(f, 1) - dt.timedelta(days=1)).day)))
                f = sumar_meses(f, 1)
        elif frec.startswith("anual"):
            for a in range(desde.year, hasta.year + 1):
                try:
                    fechas.append(dt.date(a, mes, dia))
                except ValueError:
                    fechas.append(dt.date(a, mes, 28))
        elif frec.startswith("semanal"):
            f = desde + dt.timedelta(days=(dia - 1 - desde.weekday()) % 7)
            while f <= hasta:
                fechas.append(f)
                f += dt.timedelta(days=7)
        else:
            m = re.search(r"cada\s+(\d+)", frec)
            if not m:
                continue
            paso = int(m.group(1))
            base = _fecha(r.get("inicio") or r.get("desde")) or desde
            f = base
            while f <= hasta:
                if f >= desde:
                    fechas.append(f)
                f += dt.timedelta(days=paso)
        for f in fechas:
            if not (desde <= f <= hasta):
                continue
            real = habil_anterior(f, cal) if corr.startswith("ant") else habil_siguiente(f, cal)
            salida.append({"nombre": nombre, "fecha": f, "real": real, "responsable": resp,
                           "motivo": cal.motivo(f) if real != f else ""})
    salida.sort(key=lambda x: (x["real"], x["nombre"]))
    return salida


def informe_recurrentes(lista, desde, hasta):
    if not lista:
        return "No hay obligaciones en ese período (revisar columnas: nombre, frecuencia, dia, mes, corrimiento)."
    lineas = [f"Obligaciones del {_fmt(desde)} al {_fmt(hasta)}: {len(lista)}"]
    for x in lista:
        corr = f" (el {_fmt(x['fecha'])} es {x['motivo']})" if x["motivo"] else ""
        lineas.append(f"- {_fmt(x['real'])}: {x['nombre']}" + (f" [{x['responsable']}]" if x["responsable"] else "") + corr)
    return "\n".join(lineas)


# ------------------------------------------------------------------ 3. alquiler con ajuste por índice

def alquiler(inicio, fin, monto, cada_meses, hoy=None, indice_base=None, indice_actual=None):
    """Próximos ajustes de un alquiler y, si se cargan los dos valores del índice, el monto ajustado."""
    hoy = hoy or dt.date.today()
    if cada_meses < 1:
        raise ValueError("La periodicidad del ajuste tiene que ser de 1 mes o más")
    ajustes, f = [], sumar_meses(inicio, cada_meses)
    while f <= fin:
        ajustes.append(f)
        f = sumar_meses(f, cada_meses)
    proximo = next((a for a in ajustes if a >= hoy), None)
    res = {"ajustes": ajustes, "proximo": proximo, "dias_fin": (fin - hoy).days, "fin": fin, "monto": monto,
           "ajustado": None, "variacion": None}
    if indice_base and indice_actual:
        res["variacion"] = indice_actual / indice_base - 1
        res["ajustado"] = round(monto * indice_actual / indice_base, 2)
    return res


def informe_alquiler(r):
    lineas = [f"Ajustes previstos: {len(r['ajustes'])} (" + ", ".join(_fmt(a) for a in r["ajustes"][:12]) +
              (" ..." if len(r["ajustes"]) > 12 else "") + ")",
              f"Próximo ajuste: {_fmt(r['proximo'])}" if r["proximo"] else "No quedan ajustes antes del fin del contrato."]
    if r["ajustado"] is not None:
        lineas.append(f"Con los índices cargados: variación {r['variacion'] * 100:.2f} %; "
                      f"$ {_monto(r['monto'])} pasa a $ {_monto(r['ajustado'])}.")
    else:
        lineas.append("Para calcular el monto, cargar el valor del índice al inicio y el actual (--base y --actual).")
    if r["dias_fin"] < 0:
        lineas.append(f"El contrato venció el {_fmt(r['fin'])}.")
    elif r["dias_fin"] <= 90:
        lineas.append(f"ALERTA: el contrato termina el {_fmt(r['fin'])} (faltan {r['dias_fin']} días).")
    lineas.append("El índice y la forma de ajuste salen del contrato; el programa solo hace la cuenta.")
    return "\n".join(lineas)


# ------------------------------------------------------------------ 4. poderes y facultades de firma

def controlar_poder(filas, apoderado, acto="", monto=None, fecha=None):
    """Busca al apoderado en el registro y dice si puede firmar. Columnas: apoderado, poderdante,
    tipo, facultades, otorgamiento, vencimiento, estado (vigente o revocado), limite_monto, instrumento."""
    fecha = fecha or dt.date.today()
    buscado = _sin_tildes(apoderado)
    candidatos = []
    for f in filas:
        nom = _texto(f.get("apoderado") or f.get("nombre") or f.get("autoridad"))
        if nom and buscado and buscado in _sin_tildes(nom):
            candidatos.append(f)
    if not candidatos:
        return {"veredicto": "No figura", "detalle": [f"No hay ningún poder ni cargo de '{apoderado}' en el registro."], "fila": None}
    resultados = []
    for f in candidatos:
        det = []
        estado = _texto(f.get("estado")).lower()
        try:
            vence = _fecha(f.get("vencimiento") or f.get("hasta"))
            otorg = _fecha(f.get("otorgamiento") or f.get("desde") or f.get("fecha"))
        except ValueError:
            vence = otorg = None
        fac = _texto(f.get("facultades")).lower()
        tope = _numero(f.get("limite_monto") or f.get("tope") or f.get("limite"))
        veredicto = "Vigente y habilitado"
        if "revoc" in estado:
            veredicto = "Revocado"
        elif vence and vence < fecha:
            veredicto = "Vencido"
            det.append(f"venció el {_fmt(vence)}")
        elif otorg and otorg > fecha:
            veredicto = "Todavía no vigente"
        elif acto and fac and "general" not in _texto(f.get("tipo")).lower() and not _acto_en(acto, fac):
            veredicto = "Acto no contemplado"
            det.append(f"facultades: {_texto(f.get('facultades'))}")
        elif tope is not None and monto is not None and monto > tope:
            veredicto = "Excede el límite de monto"
            det.append(f"límite {_monto(tope)}, acto por {_monto(monto)}")
        if vence and veredicto == "Vigente y habilitado" and (vence - fecha).days <= 30:
            det.append(f"ojo: vence el {_fmt(vence)}")
        inst = _texto(f.get("instrumento") or f.get("escritura"))
        if inst:
            det.append(f"instrumento: {inst}")
        resultados.append((veredicto, det, f))
    resultados.sort(key=lambda x: x[0] != "Vigente y habilitado")
    v, det, f = resultados[0]
    return {"veredicto": v, "detalle": det, "fila": f, "otros": len(resultados) - 1}


def _acto_en(acto, facultades):
    palabras = [p for p in re.findall(r"\w{4,}", acto.lower())]
    return any(p[:6] in facultades for p in palabras) if palabras else True


def informe_poder(r):
    lineas = [f"Veredicto: {r['veredicto'].upper()}"] + [f"- {d}" for d in r["detalle"]]
    if r.get("otros"):
        lineas.append(f"(Hay {r['otros']} registro(s) más de la misma persona.)")
    lineas.append("Controlar siempre el instrumento original antes de firmar.")
    return "\n".join(lineas)


# ------------------------------------------------------------------ 5. intereses con tasas del usuario

def intereses(capital, desde, hasta, tasas):
    """Interés simple por tramos. tasas: lista de (fecha_desde, tasa_anual_en_por_ciento), la cargás vos.
    Devuelve {"tramos": [...], "interes": x, "total": y, "dias": n}."""
    if hasta <= desde:
        raise ValueError("La fecha final tiene que ser posterior a la inicial")
    if not tasas:
        raise ValueError("Falta la tabla de tasas (el programa no trae tasas: se cargan según el contrato o la sentencia)")
    tasas = sorted(tasas)
    tramos, total_int = [], 0.0
    for i, (f0, tasa) in enumerate(tasas):
        f1 = tasas[i + 1][0] if i + 1 < len(tasas) else hasta
        a, b = max(f0, desde), min(f1, hasta)
        if b <= a:
            continue
        dias = (b - a).days
        interes = capital * tasa / 100 * dias / 365
        total_int += interes
        tramos.append({"desde": a, "hasta": b, "dias": dias, "tasa": tasa, "interes": round(interes, 2)})
    if not tramos or tramos[0]["desde"] > desde:
        raise ValueError("La tabla de tasas no cubre la fecha inicial: agregá una tasa desde esa fecha o antes")
    return {"capital": capital, "tramos": tramos, "interes": round(total_int, 2),
            "total": round(capital + total_int, 2), "dias": (hasta - desde).days}


def leer_tasas(filas):
    salida = []
    for f in filas:
        d = _fecha(f.get("desde") or f.get("fecha"))
        t = _numero(f.get("tasa") or f.get("tasa_anual"))
        if d and t is not None:
            salida.append((d, t))
    return salida


def informe_intereses(r):
    lineas = [f"Capital: $ {_monto(r['capital'])} | {r['dias']} días"]
    for t in r["tramos"]:
        lineas.append(f"- {_fmt(t['desde'])} al {_fmt(t['hasta'])}: {t['dias']} días al {t['tasa']} % anual = $ {_monto(t['interes'])}")
    lineas += [f"Intereses: $ {_monto(r['interes'])}", f"TOTAL: $ {_monto(r['total'])}",
               "Interés simple, año de 365 días, con las tasas cargadas por el usuario. Verificar que la tasa sea la pactada o la que fijó el juez."]
    return "\n".join(lineas)


# ------------------------------------------------------------------ 6. juicios y contingencias

def juicios(filas, hoy=None, sin_mov_dias=90, proximos_dias=15):
    """Registro de juicios y reclamos de la empresa. Columnas: expediente, fuero, contraparte, monto,
    moneda, estado, ultimo_movimiento, proxima_actuacion, responsable. No estima probabilidades."""
    hoy = hoy or dt.date.today()
    activos, cerrados, quietos, proximos, por_estado, monto = [], 0, [], [], {}, {}
    for f in filas:
        exp = _texto(f.get("expediente") or f.get("causa") or f.get("reclamo"))
        if not exp:
            continue
        est = _texto(f.get("estado")).lower() or "sin estado"
        if any(x in est for x in ("archiv", "termin", "cerrad", "conclu")):
            cerrados += 1
            continue
        activos.append(exp)
        por_estado[est] = por_estado.get(est, 0) + 1
        m = _numero(f.get("monto") or f.get("monto_reclamado"))
        mon = _texto(f.get("moneda")) or "$"
        if m:
            monto[mon] = monto.get(mon, 0) + m
        try:
            ult = _fecha(f.get("ultimo_movimiento") or f.get("último movimiento") or f.get("ultimo"))
            prox = _fecha(f.get("proxima_actuacion") or f.get("próxima actuación") or f.get("proxima"))
        except ValueError:
            ult = prox = None
        if ult and (hoy - ult).days >= sin_mov_dias:
            quietos.append((exp, (hoy - ult).days))
        if prox and 0 <= (prox - hoy).days <= proximos_dias:
            proximos.append((prox, exp, _texto(f.get("responsable"))))
    return {"activos": len(activos), "cerrados": cerrados, "por_estado": por_estado, "monto": monto,
            "quietos": sorted(quietos, key=lambda x: -x[1]), "proximos": sorted(proximos),
            "sin_mov_dias": sin_mov_dias, "proximos_dias": proximos_dias, "hoy": hoy}


def informe_juicios(r):
    lineas = [f"Juicios y reclamos activos: {r['activos']} (cerrados o archivados: {r['cerrados']})."]
    if r["por_estado"]:
        lineas.append("Por estado: " + ", ".join(f"{k}: {v}" for k, v in sorted(r["por_estado"].items())))
    if r["monto"]:
        lineas.append("Monto reclamado en total (sin intereses ni costas): " +
                      "; ".join(f"{k} {_monto(v)}" for k, v in r["monto"].items()))
    if r["proximos"]:
        lineas.append(f"Próximas actuaciones ({r['proximos_dias']} días):")
        lineas += [f"- {_fmt(p)}: {e}" + (f" [{resp}]" if resp else "") for p, e, resp in r["proximos"]]
    if r["quietos"]:
        lineas.append(f"Sin movimiento hace {r['sin_mov_dias']} días o más: {len(r['quietos'])}")
        lineas += [f"- {e}: {d} días" for e, d in r["quietos"][:20]]
    lineas.append("Es un resumen de la planilla: no es una previsión contable ni una opinión sobre el resultado.")
    return "\n".join(lineas)


# ------------------------------------------------------------------ 7. checklist de contrato contra la política

POLITICA = [
    {"id": "renovacion_automatica", "pregunta": "¿Se renueva solo si nadie avisa?", "si": "revisar"},
    {"id": "rescision_sin_preaviso", "pregunta": "¿La otra parte puede rescindir sin preaviso ni costo?", "si": "revisar"},
    {"id": "jurisdiccion_ajena", "pregunta": "¿Fija tribunales o arbitraje fuera de la provincia de la empresa?", "si": "revisar"},
    {"id": "moneda_o_indice", "pregunta": "¿Precio en moneda extranjera o con ajuste por índice?", "si": "revisar"},
    {"id": "sin_tope_responsabilidad", "pregunta": "¿La empresa responde sin tope?", "si": "bloquear"},
    {"id": "multa_alta", "pregunta": "¿Hay multas o penalidades a cargo de la empresa?", "si": "revisar"},
    {"id": "exclusividad", "pregunta": "¿La empresa queda atada con exclusividad o no competencia?", "si": "revisar"},
    {"id": "cesion_libre", "pregunta": "¿La otra parte puede ceder el contrato sin permiso?", "si": "revisar"},
    {"id": "datos_personales", "pregunta": "¿Se comparten datos personales de clientes o empleados?", "si": "revisar"},
    {"id": "propiedad_intelectual", "pregunta": "¿Lo que desarrolla la empresa pasa a ser de la otra parte?", "si": "revisar"},
    {"id": "garantia_personal", "pregunta": "¿Firma un socio o director como garante personal?", "si": "bloquear"},
    {"id": "sin_firma_facultada", "pregunta": "¿Firma alguien sin poder o cargo verificado?", "si": "bloquear"},
]

FIRMAS = [(0, "responsable del área"), (1_000_000, "gerencia"), (10_000_000, "dirección o apoderado general")]


def cargar_politica(ruta):
    """Política propia en YAML: lista de {id, pregunta, si: revisar|bloquear} y, opcional, firmas: [[monto, nivel], ...]."""
    import yaml
    with open(ruta, encoding="utf-8") as f:
        datos = yaml.safe_load(f) or {}
    pol = datos.get("reglas") or POLITICA
    firmas = [tuple(x) for x in datos.get("firmas", [])] or FIRMAS
    return pol, firmas


def checklist(respuestas, monto=None, politica=None, firmas=None):
    """respuestas: {id: True/False}. Devuelve dictamen (Aprobado por regla, Requiere revisión de legales,
    Bloqueado por política), reglas disparadas, preguntas sin responder y nivel de firma."""
    politica = politica or POLITICA
    firmas = sorted(firmas or FIRMAS)
    revisar, bloquear, faltan = [], [], []
    for r in politica:
        if r["id"] not in respuestas:
            faltan.append(r["pregunta"])
            continue
        if respuestas[r["id"]]:
            (bloquear if r.get("si") == "bloquear" else revisar).append(r["pregunta"])
    dictamen = "Bloqueado por política" if bloquear else "Requiere revisión de legales" if (revisar or faltan) else "Aprobado por regla"
    nivel = None
    if monto is not None:
        for umbral, quien in firmas:
            if monto >= umbral:
                nivel = quien
    return {"dictamen": dictamen, "bloquear": bloquear, "revisar": revisar, "faltan": faltan, "firma": nivel}


def informe_checklist(r):
    lineas = [f"Dictamen: {r['dictamen'].upper()}"]
    if r["bloquear"]:
        lineas += ["Bloquea:"] + [f"- {x}" for x in r["bloquear"]]
    if r["revisar"]:
        lineas += ["Para revisar:"] + [f"- {x}" for x in r["revisar"]]
    if r["faltan"]:
        lineas += ["Sin responder (cuentan como revisar):"] + [f"- {x}" for x in r["faltan"]]
    if r["firma"]:
        lineas.append(f"Nivel de firma por el monto: {r['firma']}.")
    lineas.append("Es un control por reglas de la empresa: no reemplaza la lectura del contrato.")
    return "\n".join(lineas)


# ------------------------------------------------------------------ 8. calendario societario

def societario(cierre, hoy=None, meses_asamblea=None, designacion=None, ejercicios_mandato=None, cal=None):
    """Fechas de asamblea o reunión de socios y de vencimiento de mandatos.

    cierre: fecha de cierre del ejercicio (cualquier año; se usa día y mes).
    meses_asamblea: plazo para tratar el balance, según estatuto y ley: lo carga el usuario.
    designacion + ejercicios_mandato: fecha de designación y cantidad de ejercicios del mandato."""
    hoy = hoy or dt.date.today()
    cal = cal or plazos.Calendario()
    prox_cierre = dt.date(hoy.year, cierre.month, min(cierre.day, 28 if cierre.month == 2 else cierre.day))
    ult_cierre = prox_cierre if prox_cierre <= hoy else dt.date(hoy.year - 1, prox_cierre.month, prox_cierre.day)
    if prox_cierre <= hoy:
        prox_cierre = dt.date(hoy.year + 1, prox_cierre.month, prox_cierre.day)
    res = {"ultimo_cierre": ult_cierre, "proximo_cierre": prox_cierre, "limite_asamblea": None, "mandato_vence": None,
           "meses_asamblea": meses_asamblea}
    if meses_asamblea:
        lim = habil_anterior(sumar_meses(ult_cierre, int(meses_asamblea)), cal)
        if lim < hoy:
            lim = habil_anterior(sumar_meses(prox_cierre, int(meses_asamblea)), cal)
        res["limite_asamblea"] = lim
    if designacion and ejercicios_mandato:
        # el mandato dura hasta la asamblea que trata el último ejercicio del período
        primer = dt.date(designacion.year, prox_cierre.month, prox_cierre.day)
        if primer < designacion:
            primer = dt.date(designacion.year + 1, primer.month, primer.day)
        ultimo_ej = dt.date(primer.year + int(ejercicios_mandato) - 1, primer.month, primer.day)
        res["mandato_cierre"] = ultimo_ej
        res["mandato_vence"] = sumar_meses(ultimo_ej, int(meses_asamblea)) if meses_asamblea else ultimo_ej
    return res


def informe_societario(r):
    lineas = [f"Último cierre: {_fmt(r['ultimo_cierre'])}. Próximo cierre: {_fmt(r['proximo_cierre'])}."]
    if r["limite_asamblea"]:
        lineas.append(f"Asamblea o reunión de socios que trate el balance: a más tardar el {_fmt(r['limite_asamblea'])} "
                      f"(plazo cargado: {r['meses_asamblea']} meses desde el cierre; confirmarlo con el estatuto y la ley: A VERIFICAR).")
    else:
        lineas.append("Para la fecha de asamblea, cargar el plazo en meses que fija el estatuto (--meses).")
    if r["mandato_vence"]:
        lineas.append(f"Mandato: cubre hasta el ejercicio que cierra el {_fmt(r['mandato_cierre'])}; "
                      f"renovar autoridades en la asamblea que lo trate (a más tardar {_fmt(r['mandato_vence'])}).")
    lineas.append("Las fechas de convocatoria y publicación dependen del tipo societario y del estatuto: el programa no las supone.")
    return "\n".join(lineas)


# ------------------------------------------------------------------ 9. actas y libros

def actas(filas, hoy=None, dias=30, hojas_minimas=20):
    """Actas sin firmar o sin transcribir y libros con pocas hojas. Columnas: acta, fecha, firmada,
    transcripta, libro, hojas_restantes."""
    hoy = hoy or dt.date.today()
    sin_firma, sin_transcribir, libros = [], [], []
    for f in filas:
        acta = _texto(f.get("acta") or f.get("reunion") or f.get("reunión"))
        if acta:
            try:
                fecha = _fecha(f.get("fecha"))
            except ValueError:
                fecha = None
            atraso = (hoy - fecha).days if fecha else None
            if "firmada" in {k.lower() for k in f} and not _si(f.get("firmada")):
                sin_firma.append((acta, atraso))
            if "transcripta" in {k.lower() for k in f} and not _si(f.get("transcripta")):
                sin_transcribir.append((acta, atraso))
        libro = _texto(f.get("libro"))
        hojas = _numero(f.get("hojas_restantes") or f.get("folios_restantes"))
        if libro and hojas is not None and hojas <= hojas_minimas:
            libros.append((libro, int(hojas)))
    return {"sin_firma": sin_firma, "sin_transcribir": sin_transcribir, "libros": sorted(set(libros)), "dias": dias}


def informe_actas(r):
    lineas = []
    for titulo, lista in (("Actas sin firmar", r["sin_firma"]), ("Actas sin transcribir al libro", r["sin_transcribir"])):
        if lista:
            lineas.append(f"{titulo}: {len(lista)}")
            lineas += [f"- {a}" + (f" ({d} días)" + (" ATRASADA" if d is not None and d > r["dias"] else "") if d is not None else "") for a, d in lista]
    if r["libros"]:
        lineas.append("Libros con pocas hojas (pedir rúbrica del siguiente):")
        lineas += [f"- {l}: {h} hojas" for l, h in r["libros"]]
    return "\n".join(lineas) or "Actas y libros al día según la planilla."


# ------------------------------------------------------------------ 10. cobranzas por antigüedad

TRAMOS_DEUDA = ((0, "a vencer"), (1, "1 a 30 días"), (31, "31 a 60 días"), (61, "61 a 90 días"), (91, "más de 90 días"))
ETAPAS = ((0, "nada todavía"), (1, "recordatorio amable"), (31, "reclamo formal por escrito"),
          (61, "carta documento"), (91, "pasar al abogado (mediación o demanda)"))


def cobranzas(filas, hoy=None):
    """Cuenta corriente por cliente. Columnas: cliente, comprobante, vencimiento (o fecha y dias_pago),
    monto, pagado. Devuelve saldos por tramo de atraso y el orden de cobro (lo más viejo primero)."""
    hoy = hoy or dt.date.today()
    clientes, sin_fecha = {}, []
    for f in filas:
        cli = _texto(f.get("cliente") or f.get("contraparte") or f.get("deudor"))
        if not cli:
            continue
        monto = _numero(f.get("monto") or f.get("importe")) or 0
        pagado = _numero(f.get("pagado") or f.get("cobrado")) or 0
        saldo = round(monto - pagado, 2)
        if saldo <= 0:
            continue
        try:
            vence = _fecha(f.get("vencimiento") or f.get("vence"))
            if vence is None and _fecha(f.get("fecha")):
                vence = _fecha(f.get("fecha")) + dt.timedelta(days=int(_numero(f.get("dias_pago")) or 0))
        except ValueError:
            vence = None
        if vence is None:
            sin_fecha.append(cli)
            continue
        atraso = (hoy - vence).days
        tramo = [n for d, n in TRAMOS_DEUDA if atraso >= d][-1] if atraso >= 0 else "a vencer"
        if atraso <= 0:
            tramo = "a vencer"
        c = clientes.setdefault(cli, {"cliente": cli, "saldo": 0, "tramos": {}, "mas_viejo": 0, "comprobantes": 0})
        c["saldo"] += saldo
        c["tramos"][tramo] = c["tramos"].get(tramo, 0) + saldo
        c["mas_viejo"] = max(c["mas_viejo"], atraso)
        c["comprobantes"] += 1
    for c in clientes.values():
        c["etapa"] = [n for d, n in ETAPAS if c["mas_viejo"] >= d][-1] if c["mas_viejo"] > 0 else "nada todavía"
    orden = sorted(clientes.values(), key=lambda c: (-c["mas_viejo"], -c["saldo"]))
    totales = {}
    for c in orden:
        for t, v in c["tramos"].items():
            totales[t] = totales.get(t, 0) + v
    return {"clientes": orden, "totales": totales, "sin_fecha": sin_fecha, "hoy": hoy}


def informe_cobranzas(r):
    if not r["clientes"]:
        return "No hay saldos pendientes en la planilla."
    lineas = [f"Saldos pendientes al {_fmt(r['hoy'])}: {len(r['clientes'])} clientes"]
    lineas.append("Total por tramo: " + "; ".join(f"{n}: $ {_monto(r['totales'][n])}" for _, n in TRAMOS_DEUDA if n in r["totales"]))
    lineas.append("Orden de cobro (lo más atrasado primero):")
    for c in r["clientes"]:
        if c["mas_viejo"] <= 0:
            continue
        lineas.append(f"- {c['cliente']}: $ {_monto(c['saldo'])} ({c['comprobantes']} comprobantes, el más viejo con "
                      f"{c['mas_viejo']} días). Siguiente paso: {c['etapa']}")
    if r["sin_fecha"]:
        lineas.append(f"Sin fecha de vencimiento (no se pudo ubicar): {len(r['sin_fecha'])} filas")
    lineas.append("Los pasos siguen una regla fija de días; la política de la empresa puede cambiarlos.")
    return "\n".join(lineas)


# ------------------------------------------------------------------ 11. intimaciones y reclamos enviados o recibidos

def reclamos(filas, hoy=None, cal=None, escalar_dias=10):
    """Columnas: contraparte, motivo, enviado (o recibido), plazo_dias, habiles (si/no), respuesta (si/no),
    sentido (enviado o recibido). Calcula el vencimiento y qué sigue."""
    hoy = hoy or dt.date.today()
    cal = cal or plazos.Calendario()
    salida = []
    for f in filas:
        cp = _texto(f.get("contraparte") or f.get("destinatario") or f.get("remitente"))
        if not cp:
            continue
        sentido = _texto(f.get("sentido")).lower() or ("recibido" if f.get("recibido") and not f.get("enviado") else "enviado")
        try:
            base = _fecha(f.get("enviado") or f.get("recibido") or f.get("fecha"))
        except ValueError:
            base = None
        dias = int(_numero(f.get("plazo_dias") or f.get("plazo")) or 0)
        respondido = _si(f.get("respuesta") or f.get("respondido"))
        it = {"contraparte": cp, "motivo": _texto(f.get("motivo")), "sentido": sentido, "vence": None, "accion": ""}
        if not base or not dias:
            it["accion"] = "Cargar la fecha y el plazo"
        else:
            if _texto(f.get("habiles") or f.get("hábiles")).lower() in SI:
                vence, _ = cal.sumar(base, dias)
            else:
                vence = habil_siguiente(base + dt.timedelta(days=dias), cal)
            it["vence"] = vence
            falta = (vence - hoy).days
            if respondido:
                it["accion"] = "Respondido: archivar o seguir según la respuesta"
            elif sentido.startswith("recib"):
                it["accion"] = ("VENCIDO el plazo para responder: consultar ya al abogado" if falta < 0 else
                                f"Responder antes del {_fmt(vence)} (faltan {falta} días)")
            elif falta >= 0:
                it["accion"] = f"Esperar respuesta hasta el {_fmt(vence)}"
            elif -falta >= escalar_dias:
                it["accion"] = f"Sin respuesta hace {-falta} días: escalar (abogado, mediación o demanda)"
            else:
                it["accion"] = f"Venció sin respuesta el {_fmt(vence)}: reiterar o preparar el paso siguiente"
        salida.append(it)
    salida.sort(key=lambda i: (i["vence"] or dt.date.max))
    return salida


def informe_reclamos(lista):
    if not lista:
        return "No hay reclamos en la planilla (columnas: contraparte, motivo, enviado o recibido, plazo_dias, respuesta)."
    return "\n".join(f"- {i['contraparte']} ({i['sentido']}" + (f", {i['motivo']}" if i["motivo"] else "") +
                     f"): {i['accion']}" for i in lista)


# ------------------------------------------------------------------ 12. legajo de proveedores y clientes

REQUISITOS = {
    "proveedor": ["constancia fiscal", "datos de pago", "contrato o propuesta firmada"],
    "cliente": ["constancia fiscal", "contacto de pagos"],
    "contratista": ["constancia fiscal", "seguro de accidentes o ART", "seguro de responsabilidad civil", "nómina del personal"],
    "sociedad": ["estatuto o contrato social", "acta de designación de autoridades", "poder del firmante"],
}


def legajos(filas, hoy=None, requisitos=None, aviso=30):
    """Una fila por documento: contraparte, categoria, documento, vencimiento (opcional), presentado (si/no).
    Dice quién está Habilitado, Por vencer o Bloqueado y qué falta pedir."""
    hoy = hoy or dt.date.today()
    requisitos = requisitos or REQUISITOS
    por = {}
    for f in filas:
        cp = _texto(f.get("contraparte") or f.get("proveedor") or f.get("cliente"))
        if not cp:
            continue
        p = por.setdefault(cp, {"categorias": set(), "docs": {}})
        cat = _texto(f.get("categoria") or f.get("categoría")).lower()
        for c in re.split(r"[,/+]", cat):
            if c.strip():
                p["categorias"].add(c.strip())
        doc = _texto(f.get("documento")).lower()
        if doc:
            try:
                v = _fecha(f.get("vencimiento"))
            except ValueError:
                v = None
            pres = f.get("presentado")
            p["docs"][doc] = {"vence": v, "presentado": True if pres in (None, "") else _si(pres)}
    salida = []
    for cp, p in sorted(por.items()):
        exigidos = []
        for c in p["categorias"]:
            exigidos += [d for d in requisitos.get(c, []) if d not in exigidos]
        faltan, vencidos, por_vencer = [], [], []
        for d in exigidos:
            hallado = next((v for k, v in p["docs"].items() if d[:12] in k or k in d), None)
            if not hallado or not hallado["presentado"]:
                faltan.append(d)
            elif hallado["vence"] and hallado["vence"] < hoy:
                vencidos.append(d)
            elif hallado["vence"] and (hallado["vence"] - hoy).days <= aviso:
                por_vencer.append(f"{d} ({_fmt(hallado['vence'])})")
        for k, v in p["docs"].items():
            if v["vence"] and v["vence"] < hoy and not any(k.startswith(x[:12]) for x in exigidos) and k not in vencidos:
                vencidos.append(k)
        estado = "Bloqueado" if (faltan or vencidos) else "Por vencer" if por_vencer else "Habilitado"
        if not p["categorias"]:
            estado = "Sin categoría"
        salida.append({"contraparte": cp, "estado": estado, "faltan": faltan, "vencidos": vencidos, "por_vencer": por_vencer})
    return salida


def informe_legajos(lista):
    if not lista:
        return "No hay contrapartes en la planilla."
    lineas = [f"Legajos: {len(lista)} contrapartes. " + ", ".join(
        f"{e}: {sum(1 for i in lista if i['estado'] == e)}" for e in ("Bloqueado", "Por vencer", "Habilitado", "Sin categoría")
        if any(i["estado"] == e for i in lista))]
    for i in lista:
        if i["estado"] == "Habilitado":
            continue
        partes = []
        if i["faltan"]:
            partes.append("falta: " + ", ".join(i["faltan"]))
        if i["vencidos"]:
            partes.append("vencido: " + ", ".join(i["vencidos"]))
        if i["por_vencer"]:
            partes.append("por vencer: " + ", ".join(i["por_vencer"]))
        if i["estado"] == "Sin categoría":
            partes.append("cargar categoría (proveedor, cliente, contratista o sociedad)")
        lineas.append(f"- {i['contraparte']}: {i['estado'].upper()}. " + "; ".join(partes))
    lineas.append("La lista de documentos exigidos es un ejemplo: cada empresa la ajusta en un YAML propio.")
    return "\n".join(lineas)


# ------------------------------------------------------------------ 13. matriz de aprobaciones

def aprobacion(reglas, area, tipo, monto):
    """reglas: filas con area, tipo, monto_min, monto_max, aprueba, requisitos. '*' vale para cualquiera.
    Devuelve quién aprueba y qué más hace falta (la regla más específica gana)."""
    def coincide(v, buscado):
        v = _sin_tildes(v)
        return v in ("", "*", "todas", "todos") or v == _sin_tildes(buscado)
    candidatas = []
    for r in reglas:
        if not coincide(r.get("area") or r.get("área"), area) or not coincide(r.get("tipo"), tipo):
            continue
        mn = _numero(r.get("monto_min")) or 0
        mx = _numero(r.get("monto_max"))
        if monto < mn or (mx is not None and monto > mx):
            continue
        especificidad = (_texto(r.get("area") or r.get("área")) not in ("", "*")) + (_texto(r.get("tipo")) not in ("", "*"))
        candidatas.append((especificidad, mn, r))
    if not candidatas:
        return {"aprueba": None, "requisitos": "", "nota": "Ninguna regla cubre ese caso: lo decide la dirección."}
    candidatas.sort(key=lambda x: (x[0], x[1]))
    r = candidatas[-1][2]
    return {"aprueba": _texto(r.get("aprueba")), "requisitos": _texto(r.get("requisitos")), "nota": ""}


def informe_aprobacion(r):
    if not r["aprueba"]:
        return r["nota"]
    return f"Aprueba: {r['aprueba']}" + (f"\nAdemás: {r['requisitos']}" if r["requisitos"] else "")


# ------------------------------------------------------------------ 14. stock y punto de pedido

def stock(filas):
    """Columnas: codigo, descripcion, existencia, minimo (punto de pedido), consumo_diario, demora_dias, lote.
    Marca PEDIR y sugiere cuánto, sin pronósticos."""
    salida = []
    for f in filas:
        cod = _texto(f.get("codigo") or f.get("código") or f.get("sku") or f.get("descripcion"))
        if not cod:
            continue
        ex = _numero(f.get("existencia") or f.get("stock")) or 0
        consumo = _numero(f.get("consumo_diario")) or 0
        demora = _numero(f.get("demora_dias") or f.get("plazo_entrega")) or 0
        minimo = _numero(f.get("minimo") or f.get("mínimo") or f.get("punto_pedido"))
        if minimo is None:
            minimo = consumo * demora
        lote = _numero(f.get("lote") or f.get("reposicion") or f.get("reposición")) or 0
        if ex <= minimo:
            falta = max(minimo - ex + consumo * demora, lote, 1)
            salida.append({"codigo": cod, "descripcion": _texto(f.get("descripcion") or f.get("descripción")),
                           "existencia": ex, "minimo": minimo, "pedir": round(falta),
                           "dias_restantes": round(ex / consumo, 1) if consumo else None})
    salida.sort(key=lambda x: x["dias_restantes"] if x["dias_restantes"] is not None else 9e9)
    return salida


def informe_stock(lista):
    if not lista:
        return "Nada para pedir: todo está por encima del punto de pedido."
    lineas = [f"PEDIR: {len(lista)} artículos"]
    for i in lista:
        dur = f", alcanza para {i['dias_restantes']} días" if i["dias_restantes"] is not None else ""
        lineas.append(f"- {i['codigo']} {i['descripcion']}".rstrip() + f": hay {i['existencia']:g} (mínimo {i['minimo']:g}{dur}). Pedir {i['pedir']}")
    return "\n".join(lineas)
