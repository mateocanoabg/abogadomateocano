"""Herramientas chicas para pymes: prescripción, cláusulas de riesgo, papeles para cobrar,
respuesta a una carta documento recibida y datos personales.

Todas dan señales para llevar a la consulta, no conclusiones. No calculan indemnizaciones
ni impuestos. Las normas citadas están en las tablas editables de recetas/.
"""

import datetime as dt
import os
import re

import yaml

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TABLA_PRESCRIPCION = os.path.join(RAIZ, "recetas", "tabla_prescripcion.yaml")
AVISO = ("Orientativo: las leyes cambian seguido y cada provincia tiene sus propias reglas. "
         "No reemplaza la consulta con un abogado (abogadomateocano.com).")


# ------------------------------------------------------------------ 1. prescripción

def _anios(texto):
    m = re.search(r"(\d+)\s*(año|mes)", str(texto or ""))
    if not m:
        return None
    n = int(m.group(1))
    return n if m.group(2).startswith("año") else n / 12


def catalogo(ruta=None):
    """Lista de créditos de la tabla con su plazo en años (o None si es discutido)."""
    with open(ruta or TABLA_PRESCRIPCION, encoding="utf-8") as f:
        t = yaml.safe_load(f)
    out = []
    for clave, valor in t.items():
        if clave == "reglas_generales":
            continue
        filas = valor if isinstance(valor, list) else [dict(valor, tema=clave.replace("_", " "))]
        defecto = {"dos_años": 2, "un_año": 1}.get(clave)
        for f in filas:
            varios = " o " in str(f.get("plazo", ""))
            anios = None if varios else (_anios(f.get("plazo")) or defecto)
            discutido = varios or bool(re.search(r"criterio unificado|dividida|discutid", str(f.get("nota", "")), re.I))
            out.append({"tema": f["tema"], "anios": anios, "norma": f.get("norma", ""), "estado": f.get("estado", "verificar"),
                        "discutido": discutido, "nota": f.get("nota", ""), "desde": f.get("desde_cuando", "")})
    return out


def _sumar_anios(fecha, anios):
    meses = round(anios * 12)
    a, m = divmod(fecha.month - 1 + meses, 12)
    anio, mes = fecha.year + a, m + 1
    dia = fecha.day
    while True:
        try:
            return dt.date(anio, mes, dia)
        except ValueError:
            dia -= 1


def prescripcion(numero, exigible, hoy=None, cat=None):
    cat = cat or catalogo()
    if not 1 <= numero <= len(cat):
        raise ValueError(f"Elegí un número entre 1 y {len(cat)} (comando sin --tipo para ver la lista)")
    c = cat[numero - 1]
    hoy = hoy or dt.date.today()
    r = {"credito": c, "exigible": exigible, "hoy": hoy, "vence": None, "estado": "sin plazo fijo"}
    if c["anios"]:
        vence = _sumar_anios(exigible, c["anios"])
        r["vence"] = vence
        faltan = (vence - hoy).days
        r["estado"] = "posiblemente prescripta" if faltan < 0 else "próxima a vencer" if faltan <= 90 else "en plazo"
        r["faltan"] = faltan
    return r


def informe_prescripcion(r):
    c = r["credito"]
    lineas = [f"Crédito: {c['tema']} ({c['norma']})"]
    if c["estado"] != "verificado":
        lineas.append("Ojo: esta fila figura como VERIFICAR en la tabla.")
    if r["vence"]:
        lineas.append(f"Exigible desde: {r['exigible']:%d/%m/%Y}. Plazo: {c['anios']:g} año(s).")
        lineas.append(f"Vencería el {r['vence']:%d/%m/%Y}: {r['estado'].upper()}.")
    else:
        lineas.append("El plazo depende del caso: no calculo una fecha.")
    if c["discutido"]:
        lineas.append("Plazo discutido en los tribunales.")
    if c["desde"]:
        lineas.append(f"Desde cuándo corre: {c['desde']}.")
    if c["nota"]:
        lineas.append(f"Nota: {c['nota']}")
    lineas += ["Puede cambiar la fecha:",
               "- una carta documento suspende el plazo por 6 meses, una sola vez (CCyC art. 2541);",
               "- la mediación previa también suspende (CCyC art. 2542);",
               "- el reconocimiento de la deuda o la demanda lo interrumpen y empieza de nuevo (CCyC arts. 2545 y 2546).",
               "Para la consulta: el documento del crédito, la fecha de vencimiento y cualquier reclamo o pago posterior.",
               AVISO]
    return "\n".join(lineas)


def lista_creditos(cat=None):
    cat = cat or catalogo()
    lineas = ["Tipos de crédito (usá el número con --tipo):"]
    for i, c in enumerate(cat, 1):
        plazo = f"{c['anios']:g} año(s)" if c["anios"] else "según el caso"
        marca = "" if c["estado"] == "verificado" else " [verificar]"
        lineas.append(f"{i}. {c['tema']}: {plazo} ({c['norma']}){marca}")
    return "\n".join(lineas)


# ------------------------------------------------------------------ 2. cláusulas de riesgo

CLAUSULAS = [
    ("Renovación automática", r"renov\w*\s+autom|prorrog\w*\s+autom|t[áa]cita\s+reconducci|se\s+renovar[áa]",
     "Puede dejarte atado otro período si no avisás a tiempo. Anotá la fecha límite para avisar."),
    ("Jurisdicción en otro lugar", r"jurisdicci[oó]n|tribunales\s+ordinarios\s+de|competencia\s+de\s+los\s+tribunales|someten?\s+a\s+los\s+tribunales",
     "Si un juicio se hace en otra ciudad o provincia, defenderse cuesta más. Mirá qué lugar fija."),
    ("Límite o exclusión de responsabilidad", r"no\s+ser[áa]\s+responsable|limitaci[oó]n\s+de\s+(la\s+)?responsabilidad|exime\s+de\s+(toda\s+)?responsabilidad|en\s+ning[uú]n\s+caso\s+responder",
     "Puede dejarte sin reclamo si el otro falla. Mirá el tope y qué queda afuera."),
    ("Multa o penalidad", r"penalidad|multa|cl[áa]usula\s+penal|resarcimiento\s+fijo",
     "Revisá si el monto es proporcionado y si se aplica a las dos partes."),
    ("Rescisión sin causa o unilateral", r"rescindir\s+(el\s+contrato\s+)?(en\s+cualquier\s+momento|sin\s+causa|unilateral)|rescisi[oó]n\s+unilateral",
     "Mirá el preaviso y si la otra parte puede cortar sin pagar nada."),
    ("Exclusividad", r"exclusiv",
     "Puede impedirte trabajar con otros. Mirá alcance, zona y plazo."),
    ("Cambio de precio por una sola parte", r"podr[áa]\s+(modificar|actualizar|ajustar)\s+(el|los)\s+precio|precios?\s+vigentes?\s+al\s+momento|lista\s+de\s+precios\s+del\s+proveedor",
     "Si solo una parte fija el precio, conviene un índice o un tope."),
    ("Intereses o mora automática", r"inter[eé]s(es)?\s+punitorio|mora\s+autom|sin\s+necesidad\s+de\s+interpelaci",
     "Mirá la tasa y desde cuándo corre."),
    ("Cesión del contrato", r"ceder\s+(el\s+contrato|sus\s+derechos)|cesi[oó]n\s+del\s+contrato",
     "Podés terminar contratado con otra empresa que no elegiste."),
    ("Confidencialidad sin plazo", r"confidencial",
     "Mirá cuánto dura y qué pasa si se incumple."),
]


def clausulas(texto):
    hallazgos = []
    t = texto or ""
    for nombre, patron, por_que in CLAUSULAS:
        m = re.search(patron, t, flags=re.I)
        if m:
            ini = max(0, m.start() - 60)
            fin = min(len(t), m.end() + 80)
            hallazgos.append({"nombre": nombre, "por_que": por_que, "texto": " ".join(t[ini:fin].split())})
    return hallazgos


def informe_clausulas(h):
    if not h:
        return ("No encontré cláusulas de las que suelen traer problemas. Eso no quiere decir que el contrato esté bien: "
                "faltar una cláusula también es un riesgo.\n" + AVISO)
    lineas = [f"Cláusulas para mirar: {len(h)}"]
    for x in h:
        lineas += [f"- {x['nombre']}: {x['por_que']}", f"  Texto: ...{x['texto']}..."]
    lineas += ["Para la consulta: el contrato completo, quién lo redactó y si ya está firmado.", AVISO]
    return "\n".join(lineas)


# ------------------------------------------------------------------ 3. papeles para cobrar

PAPELES = {
    "cheque": "Cheque (rechazado o sin cobrar)",
    "pagare": "Pagaré firmado",
    "fce": "Factura de crédito electrónica MiPyMEs aceptada",
    "factura": "Factura común",
    "remito": "Remito firmado por quien recibió",
    "orden": "Orden de compra o pedido por escrito",
    "presupuesto": "Presupuesto aceptado o contrato firmado",
    "reconocimiento": "Reconocimiento de la deuda por escrito (mail, mensaje, nota)",
    "reclamo": "Reclamo enviado (carta documento o mail)",
}


def cobro(tiene):
    tiene = {k for k in tiene if k in PAPELES}
    titulos = [k for k in ("cheque", "pagare", "fce") if k in tiene]
    if titulos:
        nivel = "fuerte"
        texto = "Tenés un papel que puede servir para un juicio ejecutivo, que es más rápido, si cumple todos sus requisitos."
    elif {"remito", "reconocimiento"} & tiene:
        nivel = "media"
        texto = "Hay prueba de que la otra parte recibió o aceptó, pero el reclamo va por un juicio común (más largo)."
        if not ({"orden", "presupuesto"} & tiene):
            texto += " Sumá el pedido, presupuesto o contrato que muestre el precio acordado."
    else:
        nivel = "débil"
        texto = "Falta prueba de que la otra parte recibió o aceptó. Conseguí un remito firmado o un reconocimiento por escrito."
    faltan = [PAPELES[k] for k in ("remito", "reconocimiento", "reclamo") if k not in tiene and not titulos]
    notas = []
    if "cheque" in tiene:
        notas.append("Cheque: se presenta al banco dentro de 30 días de su fecha (Ley 24.452, anexo, art. 25). "
                     "La acción contra los firmantes prescribe al año (art. 61).")
    if "pagare" in tiene:
        notas.append("Pagaré: el plazo que se suele citar es de 3 años desde el vencimiento (Decreto-Ley 5965/63, art. 96, verificar).")
    if "fce" in tiene:
        notas.append("Factura de crédito electrónica: si le falta un requisito, deja de servir como título ejecutivo (Ley 27.440, arts. 5 y 8).")
    return {"nivel": nivel, "texto": texto, "faltan": faltan, "notas": notas, "tiene": [PAPELES[k] for k in sorted(tiene)]}


def informe_cobro(r):
    lineas = [f"Fuerza de tus papeles: {r['nivel'].upper()}", r["texto"]]
    if r["tiene"]:
        lineas += ["Tenés:"] + [f"- {x}" for x in r["tiene"]]
    if r["faltan"]:
        lineas += ["Conviene sumar:"] + [f"- {x}" for x in r["faltan"]]
    lineas += r["notas"]
    lineas += ["Para la consulta: todos los papeles, las fechas y lo que ya te pagaron.",
               "Qué juicio corresponde lo define el código procesal de tu provincia.", AVISO]
    return "\n".join(lineas)


# ------------------------------------------------------------------ 4. carta documento recibida

def respuesta_cd(recibida, plazo_texto, cal=None):
    """Fecha límite para contestar una intimación recibida. plazo_texto: '48 horas', '10 días hábiles', '5 días'."""
    from .plazos import Calendario
    cal = cal or Calendario()
    t = (plazo_texto or "").lower()
    m = re.search(r"(\d+)\s*(hora|d[ií]a)", t)
    if not m:
        raise ValueError("Escribí el plazo como figura en la carta: por ejemplo '48 horas' o '10 días hábiles'")
    n, unidad = int(m.group(1)), m.group(2)
    r = {"recibida": recibida, "plazo": plazo_texto}
    if unidad.startswith("hora"):
        r["corrido"] = recibida + dt.timedelta(hours=n)
        r["habil"], _ = cal.sumar(recibida, max(1, -(-n // 24)))
        r["texto"] = (f"{n} horas: contadas corridas vencen el {r['corrido']:%d/%m/%Y} a la misma hora en que la recibiste; "
                      f"si se cuentan en días hábiles, el {r['habil']:%d/%m/%Y}. Contestá antes de la primera fecha.")
    else:
        habiles = "hábil" in t or "habil" in t
        if habiles:
            r["habil"], _ = cal.sumar(recibida, n)
            r["texto"] = f"{n} días hábiles: vence el {r['habil']:%d/%m/%Y}."
        else:
            r["corrido"] = recibida + dt.timedelta(days=n)
            r["habil"], _ = cal.sumar(recibida, n)
            r["texto"] = (f"{n} días (la carta no dice si son hábiles): corridos vence el {r['corrido']:%d/%m/%Y}; "
                          f"hábiles, el {r['habil']:%d/%m/%Y}. Contestá antes de la primera fecha.")
    return r


def informe_respuesta_cd(r):
    return "\n".join([
        f"Recibida: {r['recibida']:%d/%m/%Y}. Plazo de la carta: {r['plazo']}.",
        r["texto"],
        "Si la manda un empleado o ex empleado, el silencio puede jugar en contra: consultá ya.",
        "Mientras tanto, guardá sin tocar:",
        "- la carta y el aviso de entrega del correo, con la fecha;",
        "- contratos, recibos, facturas, mails y mensajes sobre el tema;",
        "- quién la recibió y cuándo.",
        "No contestes por tu cuenta sin leerla con un abogado: lo que digas queda como prueba.",
        "No cuenta feriados provinciales que no estén cargados en el programa.",
        AVISO])


# ------------------------------------------------------------------ 5. datos personales (Ley 25.326)

PREGUNTAS_DATOS = [
    ("salud", "¿Guardás datos de salud, afiliación, religión u opiniones de clientes o empleados?",
     "Son datos sensibles: nadie está obligado a darlos y requieren más cuidado (Ley 25.326, art. 7)."),
    ("sin_aviso", "¿Pedís datos sin decir para qué los usás, quién los guarda y cómo pedir que los borren?",
     "Al pedir datos hay que informar finalidad, responsable y derechos del titular (Ley 25.326, art. 6)."),
    ("exterior", "¿Usás servicios que guardan los datos fuera del país (nube, formularios, mail masivo)?",
     "La transferencia a otros países tiene límites (Ley 25.326, art. 12). Revisá el contrato del servicio."),
    ("informes", "¿Tu base de datos se usa para dar informes a terceros (por ejemplo, de deudores)?",
     "Las bases privadas destinadas a dar informes deben inscribirse (Ley 25.326, art. 21). Para otras bases, revisá lo que pida el organismo de control."),
    ("sin_seguridad", "¿Los datos están en planillas compartidas o equipos sin clave?",
     "El responsable debe tomar medidas de seguridad (Ley 25.326, art. 9)."),
    ("sin_respuesta", "¿No tenés un circuito para contestar si alguien pide ver o borrar sus datos?",
     "El pedido de acceso se contesta en 10 días corridos y el de rectificación o supresión en 5 días hábiles (Ley 25.326, arts. 14 y 16)."),
]


def datos_personales(respuestas):
    marcados = [(p, a) for k, p, a in PREGUNTAS_DATOS if respuestas.get(k)]
    faltan = [p for k, p, _ in PREGUNTAS_DATOS if k not in respuestas]
    nivel = "alto" if len(marcados) >= 3 or respuestas.get("salud") else "medio" if marcados else "bajo"
    return {"nivel": nivel, "marcados": marcados, "faltan": faltan}


def informe_datos_personales(r):
    lineas = [f"Puntos a revisar en datos personales: {len(r['marcados'])} (nivel {r['nivel']})."]
    for p, a in r["marcados"]:
        lineas += [f"- {p}", f"  {a}"]
    if r["faltan"]:
        lineas += ["Sin responder:"] + [f"- {p}" for p in r["faltan"]]
    lineas += ["Para la consulta: qué datos pedís, dónde los guardás y qué servicios externos usás.", AVISO]
    return "\n".join(lineas)
