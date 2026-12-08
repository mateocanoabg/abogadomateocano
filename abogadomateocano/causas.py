"""Herramientas para quien lleva juicios (también los del Estado), sin IA y sin internet.

Nacieron de medir fallos y causas reales:
- muchos juicios contra el Estado terminan por caducidad de instancia (inactividad);
- buena parte de los recursos extraordinarios se rechaza por forma, sin llegar al fondo;
- las astreintes son lo que más se modifica en los recursos;
- con un código procesal nuevo, no siempre se sabe qué régimen rige para cada causa.

Funciones:
- tablero_caducidad: planilla de causas con su último impulso -> cuándo vence la caducidad.
- astreintes: cuánto se acumuló a la fecha (y con tope, si lo hay).
- revisar_recurso: lista de control de un recurso ya escrito, antes de presentarlo.
- regimen: qué norma rige según la fecha (código viejo o nuevo).

Los plazos y normas de cada provincia se cargan en recetas/*.yaml: lo que trae el programa
es un ejemplo y dice si está verificado.
"""

import csv
import datetime as dt
import os
import re

import yaml

from . import textos

RAIZ = os.path.join(os.path.dirname(__file__), "..")


def _yaml(nombre):
    for c in (os.path.join(os.getcwd(), "recetas", nombre), os.path.join(RAIZ, "recetas", nombre)):
        if os.path.exists(c):
            with open(c, encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
    return {}


def _fecha(v):
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    return textos.leer_fecha(str(v or ""))


def _sumar_meses(f, meses):
    m = f.month - 1 + meses
    a, m = f.year + m // 12, m % 12 + 1
    dias = [31, 29 if a % 4 == 0 and (a % 100 or a % 400 == 0) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]
    return dt.date(a, m, min(f.day, dias))


def _ferias(conf):
    salida = []
    for r in conf.get("ferias", []) or []:
        a, b = _fecha(r.get("desde")), _fecha(r.get("hasta"))
        if a and b:
            salida.append((a, b))
    return salida


def vence_caducidad(ultimo, meses, ferias=()):
    """Último impulso + meses; si en el medio hay feria judicial, se corre por los días de feria."""
    vence = _sumar_meses(ultimo, meses)
    extra = 0
    for a, b in ferias:
        ini, fin = max(a, ultimo), min(b, vence)
        if ini <= fin:
            extra += (fin - ini).days + 1
    return vence + dt.timedelta(days=extra)


def leer_planilla(ruta):
    filas = []
    if ruta.lower().endswith(".xlsx"):
        from openpyxl import load_workbook
        hoja = load_workbook(ruta, read_only=True, data_only=True).active
        lineas = list(hoja.iter_rows(values_only=True))
        cab = [str(c or "").strip().lower() for c in lineas[0]] if lineas else []
        for ln in lineas[1:]:
            filas.append({cab[i]: ln[i] for i in range(min(len(cab), len(ln)))})
    else:
        with open(ruta, encoding="utf-8-sig") as f:
            muestra = f.read(2048)
            f.seek(0)
            sep = ";" if muestra.count(";") > muestra.count(",") else ","
            for r in csv.DictReader(f, delimiter=sep):
                filas.append({k.strip().lower(): v for k, v in r.items() if k})
    return filas


def tablero_caducidad(filas, hoy=None, aviso_dias=30):
    """filas: dicts con causa, fuero (o instancia), ultimo_impulso. Devuelve filas con vence y estado."""
    hoy = hoy or dt.date.today()
    conf = _yaml("caducidad.yaml")
    plazos = {str(k).lower(): v for k, v in (conf.get("plazos_meses") or {}).items()}
    defecto = plazos.get("defecto", 6)
    ferias = _ferias(conf)
    salida = []
    for f in filas:
        causa = str(f.get("causa") or f.get("expediente") or f.get("caratula") or "").strip()
        if not causa:
            continue
        tipo = str(f.get("fuero") or f.get("instancia") or f.get("tipo") or "").strip().lower()
        ultimo = _fecha(f.get("ultimo_impulso") or f.get("ultimo movimiento") or f.get("ultimo_movimiento") or f.get("fecha"))
        if not ultimo:
            salida.append({"causa": causa, "estado": "sin fecha", "vence": "", "dias": "", "meses": ""})
            continue
        meses = plazos.get(tipo, defecto)
        vence = vence_caducidad(ultimo, int(meses), ferias)
        dias = (vence - hoy).days
        estado = "VENCIDA: mirar ya" if dias < 0 else "por vencer" if dias <= aviso_dias else "en plazo"
        salida.append({"causa": causa, "fuero": tipo or "defecto", "ultimo_impulso": f"{ultimo:%d/%m/%Y}",
                       "meses": meses, "vence": f"{vence:%d/%m/%Y}", "dias": dias, "estado": estado})
    orden = {"VENCIDA: mirar ya": 0, "por vencer": 1, "sin fecha": 2, "en plazo": 3}
    return sorted(salida, key=lambda x: (orden.get(x["estado"], 4), x["dias"] if x["dias"] != "" else 9999))


def informe_caducidad(tablero):
    conf = _yaml("caducidad.yaml")
    lineas = []
    if not conf.get("verificado"):
        lineas.append("Plazos de ejemplo (A VERIFICAR con el código procesal de tu provincia en recetas/caducidad.yaml).")
    for t in tablero:
        lineas.append(f"- {t['causa']}: {t['estado']}" + (f", vence {t['vence']} ({t['dias']} días)" if t["vence"] else ""))
    lineas.append("Cuenta desde el último acto de impulso. Verificá en el expediente que no haya otro posterior "
                  "y si tu código suspende el plazo en otros casos.")
    return "\n".join(lineas)


def astreintes(monto_diario, desde, hasta=None, tope=None):
    """Días corridos desde 'desde' (inclusive) hasta 'hasta' (inclusive) por el monto diario."""
    desde, hasta = _fecha(desde), _fecha(hasta) or dt.date.today()
    if not desde:
        raise ValueError("Fecha desde inválida (DD/MM/AAAA)")
    if hasta < desde:
        raise ValueError("La fecha hasta es anterior a la fecha desde")
    diario = monto_diario if isinstance(monto_diario, (int, float)) else textos.monto_a_numero(monto_diario)
    if not diario:
        raise ValueError("Monto diario inválido")
    dias = (hasta - desde).days + 1
    total = dias * diario
    topado = tope is not None and total > float(tope)
    texto = (f"{dias} días x {textos.formatear_monto(diario)} = {textos.formatear_monto(total)}"
             f" (del {desde:%d/%m/%Y} al {hasta:%d/%m/%Y}, días corridos).")
    if topado:
        texto += f" Con el tope fijado: {textos.formatear_monto(float(tope))}."
    texto += (" Las astreintes no son definitivas: el juez puede dejarlas sin efecto o reducirlas "
              "(art. 804 del Código Civil y Comercial). Verificá desde cuándo corren según la resolución que las fijó.")
    return {"dias": dias, "total": min(total, float(tope)) if topado else total, "texto": texto}


def revisar_recurso(texto, tipo="extraordinario"):
    """Lista de control sobre el escrito: qué encontré y qué no. No reemplaza leer el código."""
    conf = _yaml("antes_de_recurrir.yaml")
    puntos = (conf.get("recursos") or {}).get(tipo)
    if not puntos:
        raise ValueError(f"Tipo de recurso: {', '.join((conf.get('recursos') or {}).keys())}")
    salida = []
    for p in puntos:
        ok = bool(re.search(p["buscar"], texto or "", re.I)) if p.get("buscar") else None
        salida.append((ok, p["punto"], p.get("por_que", "")))
    return salida


def informe_recurso(res):
    faltan = [r for r in res if r[0] is False]
    lineas = [f"Lista de control: {len(res)} puntos; {len(faltan)} sin rastro en el escrito."]
    for ok, punto, por_que in res:
        marca = "OK " if ok else "FALTA" if ok is False else "MIRAR"
        lineas.append(f"[{marca}] {punto}" + (f" ({por_que})" if por_que and ok is not True else ""))
    lineas.append("Que una palabra aparezca no prueba que el punto esté bien hecho.")
    return "\n".join(lineas)


def regimen(fecha, materia=""):
    """Qué norma rige para un hecho o una causa iniciada en 'fecha', según recetas/regimenes.yaml."""
    f = _fecha(fecha)
    if not f:
        raise ValueError("Fecha inválida (DD/MM/AAAA)")
    conf = _yaml("regimenes.yaml")
    salida = []
    for r in conf.get("regimenes", []) or []:
        if materia and materia.lower() not in str(r.get("materia", "")).lower():
            continue
        vigente = None
        for tramo in sorted(r.get("tramos", []), key=lambda t: _fecha(t["desde"]) or dt.date.min):
            if (_fecha(tramo["desde"]) or dt.date.min) <= f:
                vigente = tramo
        if vigente:
            nota = "" if r.get("verificado") else " (A VERIFICAR)"
            salida.append(f"{r.get('materia')}: {vigente['norma']}{nota}. {r.get('aviso', '')}".strip())
    return "\n".join(salida) or "No hay regímenes cargados para esa materia (recetas/regimenes.yaml)."
