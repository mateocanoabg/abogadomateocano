"""Plazos en días hábiles.

Cuenta días hábiles salteando sábados, domingos, feriados nacionales y los días
que cada oficina cargue (asuetos, feriados provinciales o municipales, días no
laborables) en recetas/feriados_extra.yaml.

Si está instalada la librería libre "holidays" (licencia MIT), se usan sus
feriados nacionales de Argentina, que incluyen los traslados. Si no, se usa una
tabla propia con los feriados fijos, Carnaval y Viernes Santo; en ese caso los
feriados trasladables y los puentes se marcan "A VERIFICAR".

El cómputo empieza el día hábil siguiente a la fecha de inicio (notificación),
que es la regla general de los procedimientos administrativos. Cada oficina
debe confirmar su norma local.
"""

import datetime as dt
import os

FIJOS = {
    (1, 1): "Año Nuevo", (3, 24): "Día Nacional de la Memoria por la Verdad y la Justicia",
    (4, 2): "Día del Veterano y de los Caídos en la Guerra de Malvinas", (5, 1): "Día del Trabajador",
    (5, 25): "Día de la Revolución de Mayo", (6, 20): "Paso a la Inmortalidad del Gral. Manuel Belgrano",
    (7, 9): "Día de la Independencia", (12, 8): "Inmaculada Concepción de María", (12, 25): "Navidad",
}
TRASLADABLES = {
    (6, 17): "Paso a la Inmortalidad del Gral. Martín Miguel de Güemes",
    (8, 17): "Paso a la Inmortalidad del Gral. José de San Martín",
    (10, 12): "Día del Respeto a la Diversidad Cultural", (11, 20): "Día de la Soberanía Nacional",
}
RUTA_EXTRA = os.path.join(os.path.dirname(__file__), "..", "recetas", "feriados_extra.yaml")


def pascua(anio):
    """Domingo de Pascua (algoritmo gregoriano anónimo)."""
    a, b, c = anio % 19, anio // 100, anio % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    m = (32 + 2 * e + 2 * i - h - k) % 7
    n = (a + 11 * h + 22 * m) // 451
    mes = (h + m - 7 * n + 114) // 31
    dia = (h + m - 7 * n + 114) % 31 + 1
    return dt.date(anio, mes, dia)


def _tabla_propia(anio):
    salida = {dt.date(anio, mm, dd): n for (mm, dd), n in FIJOS.items()}
    for (mm, dd), n in TRASLADABLES.items():
        salida[dt.date(anio, mm, dd)] = n + " (A VERIFICAR: puede trasladarse)"
    p = pascua(anio)
    salida[p - dt.timedelta(days=48)] = "Carnaval"
    salida[p - dt.timedelta(days=47)] = "Carnaval"
    salida[p - dt.timedelta(days=2)] = "Viernes Santo"
    return salida


def feriados_nacionales(anio):
    try:
        import holidays  # MIT, https://github.com/vacanza/holidays
        return {d: str(n) for d, n in holidays.country_holidays("AR", years=anio).items()}
    except Exception:
        return _tabla_propia(anio)


def cargar_extra(ruta=None):
    """Lee feriados_extra.yaml: lista de {fecha: AAAA-MM-DD, motivo: texto}."""
    ruta = ruta or RUTA_EXTRA
    if not ruta or not os.path.exists(ruta):
        return {}
    import yaml
    with open(ruta, encoding="utf-8") as f:
        datos = yaml.safe_load(f) or {}
    salida = {}
    for item in datos.get("dias", []) or []:
        fecha = item.get("fecha")
        if isinstance(fecha, str):
            fecha = dt.date.fromisoformat(fecha)
        if isinstance(fecha, dt.date):
            salida[fecha] = item.get("motivo", "Día inhábil cargado por la oficina")
    return salida


RUTA_PROVINCIALES = os.path.join(os.path.dirname(__file__), "..", "recetas", "feriados_provinciales.yaml")


def _normalizar(texto):
    import unicodedata
    t = unicodedata.normalize("NFKD", str(texto or "")).encode("ascii", "ignore").decode().lower()
    return " ".join(t.split())


def cargar_provinciales(provincia, ruta=None):
    """Devuelve dos listas de (dia, mes, motivo): verificados y sin verificar, para la provincia elegida."""
    ruta = ruta or RUTA_PROVINCIALES
    if not provincia or not os.path.exists(ruta):
        return [], []
    import yaml
    with open(ruta, encoding="utf-8") as f:
        datos = (yaml.safe_load(f) or {}).get("provincias", {}) or {}
    filas = next((v for k, v in datos.items() if _normalizar(k) == _normalizar(provincia)), []) or []
    ok, dudosos = [], []
    for item in filas:
        try:
            d, m = (int(x) for x in str(item["dia"]).split("-"))
        except (KeyError, ValueError):
            continue
        motivo = f"{item.get('motivo', 'Feriado provincial')} ({item.get('norma', 'norma A VERIFICAR')})"
        (ok if item.get("verificado") is True else dudosos).append((d, m, motivo))
    return ok, dudosos


class Calendario:
    def __init__(self, extra=None, ruta_extra=None, provincia=None, ruta_provinciales=None):
        self.extra = dict(cargar_extra(ruta_extra))
        self.extra.update(extra or {})
        self._cache = {}
        self.provincia = provincia if provincia is not None else os.environ.get("AMC_PROVINCIA", "")
        self._prov_ok, self._prov_dudosos = cargar_provinciales(self.provincia, ruta_provinciales)

    def aviso(self, fecha):
        """Posible feriado provincial sin verificar (no se saltea, solo se avisa)."""
        for d, m, motivo in self._prov_dudosos:
            if fecha.day == d and fecha.month == m:
                return motivo
        return None

    def motivo(self, fecha):
        """Por qué el día es inhábil, o None si es hábil."""
        if fecha.weekday() == 5:
            return "sábado"
        if fecha.weekday() == 6:
            return "domingo"
        if fecha in self.extra:
            return self.extra[fecha]
        for d, m, motivo in self._prov_ok:
            if fecha.day == d and fecha.month == m:
                return f"Feriado provincial: {motivo}"
        if fecha.year not in self._cache:
            self._cache[fecha.year] = feriados_nacionales(fecha.year)
        return self._cache[fecha.year].get(fecha)

    def es_habil(self, fecha):
        return self.motivo(fecha) is None

    def sumar(self, inicio, dias):
        """Fecha en que vence un plazo de `dias` hábiles contados desde el día siguiente a `inicio`.

        Devuelve (vencimiento, salteados) donde salteados es la lista de (fecha, motivo)."""
        if dias < 1:
            raise ValueError("El plazo tiene que ser de 1 día o más")
        fecha, contados, salteados = inicio, 0, []
        while contados < dias:
            fecha += dt.timedelta(days=1)
            motivo = self.motivo(fecha)
            if motivo:
                salteados.append((fecha, motivo))
            else:
                contados += 1
        return fecha, salteados

    def habiles_entre(self, desde, hasta):
        """Cantidad de días hábiles después de `desde` y hasta `hasta` inclusive."""
        if hasta < desde:
            return -self.habiles_entre(hasta, desde)
        n, fecha = 0, desde
        while fecha < hasta:
            fecha += dt.timedelta(days=1)
            if self.es_habil(fecha):
                n += 1
        return n


def leer_fecha(texto):
    texto = str(texto).strip()
    for formato in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%d/%m/%y"):
        try:
            return dt.datetime.strptime(texto, formato).date()
        except ValueError:
            continue
    raise ValueError(f"Fecha no reconocida: {texto}. Usá DD/MM/AAAA")


DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def informe(inicio, dias, cal=None, hoy=None):
    cal = cal or Calendario()
    vence, salteados = cal.sumar(inicio, dias)
    hoy = hoy or dt.date.today()
    lineas = [f"Inicio (notificación): {inicio:%d/%m/%Y}",
              f"Plazo: {dias} días hábiles, desde el día hábil siguiente",
              f"VENCE: {DIAS[vence.weekday()]} {vence:%d/%m/%Y}"]
    if vence >= hoy:
        lineas.append(f"Quedan {cal.habiles_entre(hoy, vence)} días hábiles desde hoy ({hoy:%d/%m/%Y}).")
    else:
        lineas.append(f"Ya venció (hoy es {hoy:%d/%m/%Y}).")
    feriados = [(f, m) for f, m in salteados if m not in ("sábado", "domingo")]
    if feriados:
        lineas.append("Días inhábiles salteados (además de fines de semana):")
        lineas += [f"  - {f:%d/%m/%Y}: {m}" for f, m in feriados]
    dudas = []
    f = inicio
    while f < vence:
        f += dt.timedelta(days=1)
        if cal.es_habil(f) and cal.aviso(f):
            dudas.append((f, cal.aviso(f)))
    if dudas:
        lineas.append("VERIFICAR: posible feriado provincial dentro del plazo (no se descontó porque no está verificado):")
        lineas += [f"  - {x:%d/%m/%Y}: {m}" for x, m in dudas]
    if not getattr(cal, "provincia", ""):
        lineas.append("No se eligió provincia (AMC_PROVINCIA): no se contaron feriados provinciales.")
    lineas.append("Controlá asuetos y feriados locales en recetas/feriados_extra.yaml y la norma de tu jurisdicción.")
    return "\n".join(lineas)
