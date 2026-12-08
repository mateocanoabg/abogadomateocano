"""Herramientas para quien trabaja dentro de un juzgado u oficina de despacho, sin IA y sin internet.

Pensadas para jueces, funcionarios judiciales y secretarios, y válidas para cualquier
oficina que dicte providencias. Son neutrales: no juzgan a nadie ni comparan juzgados.

- modelo: providencias, cédulas y oficios de una página escritos de cero, con huecos
  [COMPLETAR] donde falta un dato. No traen citas de normas: cada código procesal es distinto
  y una cita sin verificar es peor que ninguna.
- controlar_proveido: antes de firmar una providencia, ver fecha, plazos, notificación,
  fechas de audiencia en días inhábiles y normas citadas.
- causas_paradas: de una planilla, qué causas llevan semanas sin movimiento y cuándo volver
  a mirarlas (agenda de impulso).
- tiempos: de una planilla, cuánto tarda cada tipo de trámite (mediana y cuartiles), sin datos
  personales y siempre con la cantidad de casos.

Todo lo que calcula sale de la planilla que cargás vos: no es estadística oficial.
"""

import csv
import datetime as dt
import os
import re
import statistics

from . import plazos, textos, validar

H = "[COMPLETAR: {}]"

# ------------------------------------------------------------------ modelos de despacho

MODELOS = {
    "tiene_presente": {
        "tipo": "proveido", "titulo": "Se tiene presente",
        "cuerpo": ["Téngase por presentado {escrito} de {presentante}, por constituido el domicilio {domicilio} "
                   "y por acompañada la documentación que se indica.",
                   "Agréguese y téngase presente lo manifestado. Notifíquese."],
        "campos": ("escrito", "presentante", "domicilio"),
    },
    "traslado": {
        "tipo": "proveido", "titulo": "Traslado",
        "cuerpo": ["Córrase traslado de {que_se_traslada} a {parte} por el plazo de {plazo} días.",
                   "Notifíquese {como_se_notifica}."],
        "campos": ("que_se_traslada", "parte", "plazo", "como_se_notifica"),
    },
    "intimacion": {
        "tipo": "proveido", "titulo": "Intimación bajo apercibimiento",
        "cuerpo": ["Intímase a {parte} para que, dentro del plazo de {plazo} días, {que_debe_hacer}, "
                   "bajo apercibimiento de {apercibimiento}.",
                   "Notifíquese {como_se_notifica}."],
        "campos": ("parte", "plazo", "que_debe_hacer", "apercibimiento", "como_se_notifica"),
    },
    "vista": {
        "tipo": "proveido", "titulo": "Vista",
        "cuerpo": ["Dese vista de {que_se_da_en_vista} a {parte} por el plazo de {plazo} días.",
                   "Notifíquese {como_se_notifica}."],
        "campos": ("que_se_da_en_vista", "parte", "plazo", "como_se_notifica"),
    },
    "audiencia": {
        "tipo": "proveido", "titulo": "Fija audiencia",
        "cuerpo": ["Fíjase audiencia para el día {fecha_audiencia} a las {hora}, en {lugar}, "
                   "a la que deberán comparecer {quienes}.",
                   "Notifíquese {como_se_notifica}."],
        "campos": ("fecha_audiencia", "hora", "lugar", "quienes", "como_se_notifica"),
    },
    "prueba": {
        "tipo": "proveido", "titulo": "Prueba ofrecida",
        "cuerpo": ["Provéese la prueba ofrecida por {parte}: {prueba_admitida}.",
                   "Respecto de {prueba_pendiente}, {que_se_resuelve}.",
                   "Notifíquese {como_se_notifica}."],
        "campos": ("parte", "prueba_admitida", "prueba_pendiente", "que_se_resuelve", "como_se_notifica"),
    },
    "autos_a_resolver": {
        "tipo": "proveido", "titulo": "Pasan los autos a resolver",
        "cuerpo": ["Habiéndose cumplido {que_se_cumplio}, pasen los autos a resolver.",
                   "Notifíquese {como_se_notifica}."],
        "campos": ("que_se_cumplio", "como_se_notifica"),
    },
    "cedula": {
        "tipo": "cedula", "titulo": "Cédula de notificación",
        "cuerpo": ["Se hace saber a {destinatario}, en {domicilio}, que en los autos {caratula}, Expte. N° {expediente}, "
                   "se ha dictado la siguiente resolución:",
                   "{transcripcion}",
                   "{plazo_para_la_parte}",
                   "Queda Ud. debidamente notificado."],
        "campos": ("destinatario", "domicilio", "transcripcion", "plazo_para_la_parte"),
    },
    "oficio": {
        "tipo": "oficio", "titulo": "Oficio",
        "cuerpo": ["Tengo el agrado de dirigirme a Ud. en los autos {caratula}, Expte. N° {expediente}, "
                   "que tramitan ante este {organo}, a fin de solicitarle que, dentro del plazo de {plazo} días, "
                   "informe o remita {que_se_pide}.",
                   "Se acompaña copia de la resolución que ordena la medida. Saludo a Ud. muy atentamente."],
        "campos": ("destinatario", "plazo", "que_se_pide"),
    },
}
COMUNES = ("organo", "lugar_y_fecha", "caratula", "expediente", "firmante", "cargo")


def listar_modelos():
    return {k: f"{v['titulo']} ({v['tipo']})" for k, v in MODELOS.items()}


def _llenar(plantilla, datos, faltan):
    def rep(m):
        v = str(datos.get(m.group(1), "")).strip()
        if not v:
            faltan.append(m.group(1))
            return H.format(m.group(1).replace("_", " "))
        return v
    return re.sub(r"\{(\w+)\}", rep, plantilla)


def modelo(tipo, datos, destino):
    """Arma una providencia, cédula u oficio. Devuelve (ruta, datos que faltaron)."""
    if tipo not in MODELOS:
        raise ValueError("Tipo desconocido. Opciones: " + ", ".join(sorted(MODELOS)))
    import docx
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt
    from . import AUTOR
    m, faltan = MODELOS[tipo], []
    d = docx.Document()
    d.styles["Normal"].font.name = "Times New Roman"
    d.styles["Normal"].font.size = Pt(12)
    for lado in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(d.sections[0], lado, Cm(2.5))
    d.core_properties.author = AUTOR
    d.core_properties.last_modified_by = AUTOR
    d.core_properties.comments = ""

    def parrafo(txt, negrita=False, derecha=False):
        p = d.add_paragraph()
        p.add_run(txt).bold = negrita
        p.paragraph_format.space_after = Pt(8)
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if derecha else WD_ALIGN_PARAGRAPH.JUSTIFY
        return p

    if m["tipo"] == "proveido":
        parrafo(_llenar("{lugar_y_fecha}.-", datos, faltan), derecha=True)
        parrafo(_llenar("Autos: {caratula}, Expte. N° {expediente} ({organo}).", datos, faltan))
    else:
        parrafo(m["titulo"].upper(), negrita=True, derecha=True)
        parrafo(_llenar("{lugar_y_fecha}.-", datos, faltan), derecha=True)
        if tipo == "oficio":
            parrafo(_llenar("Al Sr./Sra. {destinatario}", datos, faltan))
    for linea in m["cuerpo"]:
        parrafo(_llenar(linea, datos, faltan))
    parrafo(_llenar("{firmante}\n{cargo}", datos, faltan), derecha=True)
    d.save(destino)
    return destino, sorted(set(faltan))


# ------------------------------------------------------------------ control de proveído

UNIDADES = {"un": 1, "uno": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7,
            "ocho": 8, "nueve": 9, "diez": 10, "once": 11, "doce": 12, "trece": 13, "catorce": 14,
            "quince": 15, "dieciseis": 16, "diecisiete": 17, "dieciocho": 18, "diecinueve": 19, "veinte": 20,
            "veintiun": 21, "veintiuno": 21, "veintidos": 22, "veintitres": 23, "veinticuatro": 24,
            "veinticinco": 25, "veintiseis": 26, "veintisiete": 27, "veintiocho": 28, "veintinueve": 29}
DECENAS = {"treinta": 30, "cuarenta": 40, "cincuenta": 50, "sesenta": 60, "setenta": 70, "ochenta": 80,
           "noventa": 90}


def _sin_tilde(s):
    return (s.lower().replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u"))


def palabra_a_numero(texto):
    """'cinco' -> 5, 'treinta y cinco' -> 35, 'quince' -> 15. None si no la reconoce."""
    t = _sin_tilde(texto).strip()
    if t in UNIDADES:
        return UNIDADES[t]
    if t in DECENAS:
        return DECENAS[t]
    m = re.fullmatch(r"(\w+) y (\w+)", t)
    if m and m.group(1) in DECENAS and m.group(2) in UNIDADES and UNIDADES[m.group(2)] < 10:
        return DECENAS[m.group(1)] + UNIDADES[m.group(2)]
    return None


ORDENA_PLAZO = re.compile(r"(?i)\b(c[oó]rrase traslado|d[eé]se vista|int[ií]mase|empl[aá]zase|c[ií]tase|"
                          r"traslado|vista|intimaci[oó]n|emplazamiento)\b")
NOTIFICA = re.compile(r"(?i)\b(notif[ií]quese|h[aá]gase saber|c[eé]dula|ministerio de la ley|"
                      r"por edictos|notificaci[oó]n)\b")
FIRMA = re.compile(r"(?i)\b(fdo\.?|firmado|firma digital|juez[a]?|secretari[oa]|prosecretari[oa]|"
                   r"funcionari[oa]|dr\.|dra\.)")
NORMA = re.compile(r"(?i)\b(art(?:[ií]culo|s?\.)\s*\d+|ley\s+(?:n[°º.]?\s*)?\d[\d.]*|decreto\s+(?:n[°º.]?\s*)?\d+|"
                   r"c[oó]digo\s+[a-záéíóú]+)")
VAGO = re.compile(r"(?i)\b(en el plazo de ley|plazo legal|en tiempo oportuno|oportunamente|a su tiempo|"
                  r"en breve|a la brevedad)\b")
FECHA_ANY = re.compile(r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2}\s+de\s+[A-Za-záéíóú]+\s+de(?:l)?\s+\d{4})")


def _fechas(texto):
    salida = []
    for m in FECHA_ANY.finditer(texto):
        f = textos.leer_fecha(m.group(0))
        if f:
            salida.append((f, m.group(0)))
    return salida


def _leer_texto(origen):
    """origen: ruta a un .docx, .pdf o .txt, o el texto mismo."""
    if len(origen) < 400 and os.path.exists(origen):
        from . import extraer
        return "\n".join(p.texto for p in extraer.leer(origen))
    return origen


def controlar_proveido(origen, hoy=None, cal=None):
    """Lista de (gravedad, texto) para mirar antes de firmar una providencia."""
    hoy = hoy or dt.date.today()
    cal = cal or plazos.Calendario()
    texto = _leer_texto(origen)
    hallazgos = []
    if len(texto.strip()) < 30:
        return [("alta", "El texto está vacío o casi vacío: no hay nada que controlar.")]

    for h in sorted(set(re.findall(r"\[COMPLETAR[^\]]*\]|\{\{[^}]*\}\}|X{4,}|_{6,}", texto)))[:8]:
        hallazgos.append(("alta", "Queda un hueco sin completar: " + h[:120]))

    fechas = _fechas(texto)
    if not fechas:
        hallazgos.append(("alta", "No tiene fecha: una providencia sin fecha no permite contar ningún plazo."))
    else:
        f0, original = fechas[0]
        if f0 > hoy:
            hallazgos.append(("alta", f"La fecha del proveído ({original}) es posterior a hoy."))
        elif cal.motivo(f0):
            hallazgos.append(("media", f"La fecha del proveído ({original}) cae en un día inhábil: {cal.motivo(f0)}."))
        for f, original in fechas[1:]:
            if f < f0:
                hallazgos.append(("alta", f"La fecha {original} es anterior a la del proveído."))
            elif cal.motivo(f):
                hallazgos.append(("alta", f"La fecha {original} (audiencia, vencimiento u otra) cae en un día inhábil: "
                                          f"{cal.motivo(f)}."))
            elif cal.aviso(f):
                hallazgos.append(("baja", f"La fecha {original} podría ser feriado provincial sin verificar: "
                                          f"{cal.aviso(f)}."))

    if not FIRMA.search(texto):
        hallazgos.append(("media", "No se ve quién firma (juez, secretario o funcionario): sin firma no es un acto válido."))

    ordena = ORDENA_PLAZO.search(texto)
    dias = re.findall(r"(?i)(\d{1,3})\s*\)?\s*d[ií]as", texto)
    en_letras = re.findall(r"(?i)\b([a-záéíóú]+(?: y [a-záéíóú]+)?)\s*\(\s*(\d{1,3})\s*\)\s*d[ií]as", texto)
    for letras, num in en_letras:
        n = palabra_a_numero(letras)
        if n is not None and n != int(num):
            hallazgos.append(("alta", f"El plazo dice '{letras}' en letras y '{num}' en números."))
    if ordena and not dias:
        hallazgos.append(("alta", f"Ordena '{ordena.group(0)}' pero no dice el plazo en días: la parte no sabe cuándo vence."))
    for m in VAGO.finditer(texto):
        hallazgos.append(("media", f"Plazo sin precisar ('{m.group(0)}'): conviene decir cuántos días."))
        break
    if re.search(r"(?i)\bint[ií]mase\b", texto) and not re.search(r"(?i)apercibimiento", texto):
        hallazgos.append(("media", "Intima pero no dice bajo qué apercibimiento."))
    if (ordena or dias) and not NOTIFICA.search(texto):
        hallazgos.append(("media", "Corre un plazo pero no dice cómo se notifica (cédula, domicilio electrónico, ministerio de la ley)."))
    destinatario = re.search(r"(?i)\b(?:traslado|vista|intímase|intimase|emplázase|emplazase)\b[^.]{0,200}?\b(?:a|al|a la|a los|a las)\s+\S+", texto)
    if ordena and not destinatario:
        hallazgos.append(("media", "No se identifica a quién se dirige el traslado, la vista o la intimación."))

    normas = sorted(set(m.group(0).strip() for m in NORMA.finditer(texto)))
    if normas:
        hallazgos.append(("media", "Cita normas (" + "; ".join(normas[:5]) + "): A VERIFICAR contra el texto vigente. "
                                   "El programa no las controla."))

    for a in validar.revisar_texto(texto):
        if a.startswith("Queda un hueco") or a.startswith("Palabras sin tilde"):
            continue
        hallazgos.append(("media", a))
    orden = {"alta": 0, "media": 1, "baja": 2}
    return sorted(hallazgos, key=lambda x: orden[x[0]])


def informe_proveido(hallazgos):
    if not hallazgos:
        return ("PUEDE FIRMARSE: no encontré nada para corregir. Igual, lo firma quien lo lee: "
                "este control no reemplaza la lectura.")
    altas = [h for h in hallazgos if h[0] == "alta"]
    cab = (f"NO FIRMAR TODAVÍA: {len(altas)} cosas graves." if altas else "Se puede firmar, con avisos.")
    return cab + "\n" + "\n".join(f"[{g}] {t}" for g, t in hallazgos)


# ------------------------------------------------------------------ causas paradas

CAMPOS = {
    "causa": ("causa", "expediente", "expte", "autos", "id"),
    "organo": ("juzgado", "organo", "órgano", "tribunal", "oficina"),
    "ultimo": ("ultimo_movimiento", "último movimiento", "ultimo_impulso", "último impulso", "ultima novedad",
               "última novedad", "fecha_ultimo_movimiento"),
    "tipo": ("tipo", "tipo_de_proceso", "tipo de proceso", "proceso", "materia", "tramite", "trámite"),
    "estado": ("estado", "etapa"),
}

CONTROLES = {
    30: ["¿Quedó algún escrito sin proveer?", "¿Se notificó la última resolución?"],
    60: ["¿Corre algún plazo para las partes que ya venció?", "¿Falta contestar un oficio o una cédula?"],
    90: ["¿Corresponde intimar a la parte que debe impulsar?", "¿Hay prueba pendiente que nadie está produciendo?"],
    180: ["¿Quién debe impulsar el trámite y desde cuándo?",
          "¿Corresponde consultar al superior o a la parte antes de que el tiempo sin impulso tenga consecuencias?"],
}


def _campo(fila, nombre):
    claves = CAMPOS[nombre]
    for k, v in fila.items():
        if str(k).strip().lower() in claves:
            return v
    return None


def _fecha(valor):
    if valor in (None, ""):
        return None
    if isinstance(valor, dt.datetime):
        return valor.date()
    if isinstance(valor, dt.date):
        return valor
    return textos.leer_fecha(str(valor))


def _tramo(dias):
    for limite in (180, 90, 60, 30):
        if dias >= limite:
            return limite
    return 0


def causas_paradas(filas, hoy=None, cal=None, desde_dias=30, revisar_en=10):
    """Causas sin movimiento desde hace `desde_dias` días corridos o más.

    Devuelve {"tramos": {180: [...], 90: [...], 60: [...], 30: [...]}, "sin_datos": [...], "total": n}.
    Cada item trae causa, organo, dias, ultimo, volver_a_mirar (fecha hábil) y controles."""
    hoy = hoy or dt.date.today()
    cal = cal or plazos.Calendario()
    tramos = {180: [], 90: [], 60: [], 30: []}
    sin_datos, total = [], 0
    for fila in filas:
        causa = str(_campo(fila, "causa") or "").strip()
        if not causa:
            continue
        total += 1
        try:
            ultimo = _fecha(_campo(fila, "ultimo"))
        except ValueError:
            ultimo = None
        if ultimo is None:
            sin_datos.append({"causa": causa, "nota": "falta la fecha del último movimiento o no se entiende"})
            continue
        if ultimo > hoy:
            sin_datos.append({"causa": causa, "nota": "la fecha del último movimiento es futura"})
            continue
        dias = (hoy - ultimo).days
        if dias < desde_dias:
            continue
        t = _tramo(dias)
        volver, _ = cal.sumar(hoy, revisar_en)
        tramos[t].append({"causa": causa, "organo": str(_campo(fila, "organo") or "").strip(),
                          "tipo": str(_campo(fila, "tipo") or "").strip(),
                          "dias": dias, "ultimo": ultimo, "volver_a_mirar": volver, "controles": CONTROLES[t]})
    for lista in tramos.values():
        lista.sort(key=lambda i: -i["dias"])
    return {"tramos": tramos, "sin_datos": sin_datos, "total": total}


def informe_paradas(res, hoy=None):
    hoy = hoy or dt.date.today()
    n = sum(len(v) for v in res["tramos"].values())
    lineas = [f"CAUSAS PARADAS al {hoy:%d/%m/%Y}: {n} de {res['total']} causas de la planilla."]
    nombres = {180: "180 DÍAS O MÁS SIN MOVIMIENTO", 90: "90 A 179 DÍAS", 60: "60 A 89 DÍAS", 30: "30 A 59 DÍAS"}
    for t in (180, 90, 60, 30):
        items = res["tramos"][t]
        if not items:
            continue
        lineas += ["", f"{nombres[t]} ({len(items)})"]
        lineas.append("Para mirar en cada una: " + " ".join(items[0]["controles"]))
        for i in items:
            partes = [i["causa"]]
            if i["organo"]:
                partes.append(i["organo"])
            if i["tipo"]:
                partes.append(i["tipo"])
            partes.append(f"{i['dias']} días desde el {i['ultimo']:%d/%m/%Y}")
            partes.append(f"volver a mirar el {i['volver_a_mirar']:%d/%m/%Y}")
            lineas.append("- " + " | ".join(partes))
    if res["sin_datos"]:
        lineas += ["", f"FALTAN DATOS ({len(res['sin_datos'])})"]
        lineas += [f"- {i['causa']}: {i['nota']}" for i in res["sin_datos"]]
    if n == 0 and not res["sin_datos"]:
        lineas.append("Ninguna causa de la planilla lleva tanto tiempo quieta.")
    lineas += ["", "Los días se cuentan desde la fecha que cargaste, en días corridos. El programa no consulta el sistema "
                   "judicial ni calcula la caducidad: para eso, el comando caducidad."]
    return "\n".join(lineas)


def guardar_agenda_csv(res, destino):
    """Agenda de impulso en una planilla: una fila por causa parada."""
    with open(destino, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["causa", "organo", "tipo", "dias_sin_movimiento", "ultimo_movimiento", "volver_a_mirar"])
        for t in (180, 90, 60, 30):
            for i in res["tramos"][t]:
                w.writerow([textos.celda_csv(i["causa"]), textos.celda_csv(i["organo"]), textos.celda_csv(i["tipo"]),
                            i["dias"], f"{i['ultimo']:%d/%m/%Y}", f"{i['volver_a_mirar']:%d/%m/%Y}"])
    return destino


# ------------------------------------------------------------------ tiempos por tipo de trámite

MAX_CATEGORIAS = 30


def _cuartiles(valores):
    if len(valores) < 2:
        return valores[0], valores[0]
    q = statistics.quantiles(valores, n=4, method="inclusive")
    return q[0], q[2]


def tiempos(filas, desde, hasta, por="", minimo=5):
    """Cuánto pasa entre dos fechas de una planilla, en días corridos.

    desde y hasta son nombres de columnas (por ejemplo ingreso y primer_proveido, o autos y sentencia).
    por es la columna que agrupa (tipo de proceso, materia). Solo lee esas tres columnas: nunca
    muestra causas, partes ni nombres. Los grupos con menos de `minimo` casos no muestran cifras."""
    d_, h_, p_ = (desde or "").strip().lower(), (hasta or "").strip().lower(), (por or "").strip().lower()
    if not d_ or not h_:
        raise ValueError("Indicá las dos columnas de fechas: desde y hasta.")
    grupos, descartados, leidos = {}, {"sin_fecha": 0, "negativos": 0}, 0
    for fila in filas:
        norm = {str(k).strip().lower(): v for k, v in fila.items()}
        if d_ not in norm or h_ not in norm or (p_ and p_ not in norm):
            raise ValueError("La planilla no tiene alguna de las columnas pedidas: " + ", ".join(x for x in (d_, h_, p_) if x))
        leidos += 1
        try:
            a, b = _fecha(norm[d_]), _fecha(norm[h_])
        except ValueError:
            a = b = None
        if a is None or b is None:
            descartados["sin_fecha"] += 1
            continue
        if b < a:
            descartados["negativos"] += 1
            continue
        clave = str(norm[p_]).strip() if p_ else "todos"
        grupos.setdefault(clave or "(sin dato)", []).append((b - a).days)
    if len(grupos) > MAX_CATEGORIAS:
        raise ValueError(f"La columna '{por}' tiene {len(grupos)} valores distintos: parece una columna de nombres o de "
                         f"números de causa. Elegí una que agrupe por tipo de trámite o materia.")
    filas_out = []
    for clave, vals in sorted(grupos.items(), key=lambda kv: -len(kv[1])):
        vals.sort()
        item = {"grupo": clave, "casos": len(vals)}
        if len(vals) >= minimo:
            q1, q3 = _cuartiles(vals)
            item.update(mediana=statistics.median(vals), q1=q1, q3=q3, minimo=vals[0], maximo=vals[-1])
        filas_out.append(item)
    return {"filas": filas_out, "leidos": leidos, "descartados": descartados, "minimo": minimo,
            "desde": d_, "hasta": h_, "por": p_}


def _num(x):
    return str(int(x)) if float(x).is_integer() else f"{x:.1f}".replace(".", ",")


def informe_tiempos(res, hoy=None):
    hoy = hoy or dt.date.today()
    usados = sum(f["casos"] for f in res["filas"])
    lineas = [f"TIEMPO ENTRE '{res['desde']}' Y '{res['hasta']}' al {hoy:%d/%m/%Y} ({usados} casos de {res['leidos']} filas)."]
    for f in res["filas"]:
        if "mediana" in f:
            lineas.append(f"- {f['grupo']}: {f['casos']} casos | mediana {_num(f['mediana'])} días | la mitad central "
                          f"entre {_num(f['q1'])} y {_num(f['q3'])} | de {f['minimo']} a {f['maximo']}")
        else:
            lineas.append(f"- {f['grupo']}: {f['casos']} casos (menos de {res['minimo']}: sin cifras, serían engañosas)")
    d = res["descartados"]
    if d["sin_fecha"] or d["negativos"]:
        lineas.append(f"Se dejaron afuera {d['sin_fecha']} filas sin fecha legible y {d['negativos']} con la segunda fecha "
                      "anterior a la primera: revisá la planilla.")
    lineas += ["", "Días corridos. Son los datos de la planilla que cargaste, no estadística oficial, y no dicen nada "
                   "sobre ningún juzgado en particular."]
    return "\n".join(lineas)


def guardar_tiempos_csv(res, destino, hoy=None):
    """Tabla anónima: grupo, casos, mediana y cuartiles. Sin causas ni nombres."""
    hoy = hoy or dt.date.today()
    with open(destino, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["grupo", "casos", "mediana_dias", "cuartil_1", "cuartil_3", "minimo", "maximo", "fecha_de_corte"])
        for i in res["filas"]:
            if "mediana" in i:
                w.writerow([textos.celda_csv(i["grupo"]), i["casos"], i["mediana"], i["q1"], i["q3"], i["minimo"],
                            i["maximo"], f"{hoy:%d/%m/%Y}"])
            else:
                w.writerow([textos.celda_csv(i["grupo"]), i["casos"], "", "", "", "", "", f"{hoy:%d/%m/%Y}"])
    return destino
