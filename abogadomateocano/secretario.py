"""Lo que hace un secretario o una secretaria jurídica, sin IA y sin internet.

Tres tareas que se repiten todos los días en un estudio o en una asesoría de gobierno:

- parte_diario: de una planilla de causas o expedientes, qué hay que mirar hoy
  (vencido, vence hoy, vence pronto, quieto hace semanas, sin datos);
- escrito_corto: trámites de una página (pronto despacho, acompaña documentación,
  prórroga, copias, autorización, domicilio electrónico) con huecos [COMPLETAR];
- control_salida: antes de entregar un Word o un PDF, ver que no salga con huecos,
  comentarios, cambios sin aceptar, datos del autor ni rastros de herramientas.

Ningún escrito trae citas de normas: los códigos procesales cambian de una provincia a otra
y una cita sin verificar es peor que no citar. Lo que el programa no sabe queda como hueco.
"""

import collections
import datetime as dt
import os
import re
import zipfile

from . import plazos, textos, validar

ETIQUETAS = (
    ("causa", ("causa", "expediente", "expte", "autos")),
    ("organo", ("juzgado", "organo", "órgano", "tribunal", "oficina")),
    ("vence", ("vencimiento", "vence", "plazo", "fecha limite", "fecha límite")),
    ("movimiento", ("ultimo_movimiento", "último movimiento", "ultimo_impulso", "ultima novedad", "última novedad")),
    ("tarea", ("tarea", "que_hacer", "qué hacer", "pendiente")),
    ("responsable", ("responsable", "a cargo")),
)


def _campo(fila, nombre):
    claves = dict(ETIQUETAS)[nombre]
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


def parte_diario(filas, hoy=None, cal=None, dias_pronto=3, dias_quieto=45):
    """filas: dicts de una planilla. Devuelve {grupo: [dict]} con los grupos
    vencido, hoy, pronto, quieto y sin_datos, y dentro de cada uno lo más urgente primero."""
    hoy = hoy or dt.date.today()
    cal = cal or plazos.Calendario()
    grupos = collections.OrderedDict((g, []) for g in ("vencido", "hoy", "pronto", "quieto", "sin_datos"))
    for fila in filas:
        causa = str(_campo(fila, "causa") or "").strip()
        if not causa:
            continue
        item = {"causa": causa, "organo": str(_campo(fila, "organo") or "").strip(),
                "tarea": str(_campo(fila, "tarea") or "").strip(),
                "responsable": str(_campo(fila, "responsable") or "").strip(),
                "vence": None, "dias": None, "quieto_dias": None}
        try:
            vence = _fecha(_campo(fila, "vence"))
            mov = _fecha(_campo(fila, "movimiento"))
        except ValueError:
            grupos["sin_datos"].append(dict(item, nota="fecha ilegible: corregila en la planilla"))
            continue
        item["vence"] = vence
        if mov:
            item["quieto_dias"] = (hoy - mov).days
        if vence:
            if vence < hoy:
                item["dias"] = -cal.habiles_entre(vence, hoy)
                grupos["vencido"].append(item)
            elif vence == hoy:
                item["dias"] = 0
                grupos["hoy"].append(item)
            else:
                item["dias"] = cal.habiles_entre(hoy, vence)
                if item["dias"] <= dias_pronto:
                    grupos["pronto"].append(item)
                elif item["quieto_dias"] is not None and item["quieto_dias"] >= dias_quieto:
                    grupos["quieto"].append(item)
        elif item["quieto_dias"] is not None and item["quieto_dias"] >= dias_quieto:
            grupos["quieto"].append(item)
        else:
            grupos["sin_datos"].append(dict(item, nota="sin vencimiento ni movimiento cargado"))
    grupos["vencido"].sort(key=lambda i: i["vence"])
    grupos["pronto"].sort(key=lambda i: i["vence"])
    grupos["quieto"].sort(key=lambda i: -(i["quieto_dias"] or 0))
    return grupos


TITULOS = {"vencido": "VENCIDOS (revisar primero)", "hoy": "VENCEN HOY", "pronto": "VENCEN EN LOS PRÓXIMOS DÍAS HÁBILES",
           "quieto": "SIN MOVIMIENTO HACE SEMANAS", "sin_datos": "FALTAN DATOS EN LA PLANILLA"}


def informe_parte(grupos, hoy=None):
    hoy = hoy or dt.date.today()
    total = sum(len(v) for v in grupos.values())
    lineas = [f"PARTE DEL DÍA {hoy:%d/%m/%Y}: {total} causas para mirar."]
    for g, items in grupos.items():
        if not items:
            continue
        lineas.append("")
        lineas.append(f"{TITULOS[g]} ({len(items)})")
        for i in items:
            partes = [i["causa"]]
            if i["organo"]:
                partes.append(i["organo"])
            if i["vence"]:
                partes.append(f"vence {i['vence']:%d/%m/%Y}")
                if g == "vencido":
                    partes.append(f"hace {-i['dias']} días hábiles")
                elif g == "pronto":
                    partes.append(f"en {i['dias']} días hábiles")
            if g == "quieto":
                partes.append(f"{i['quieto_dias']} días sin movimiento")
            if i["tarea"]:
                partes.append("hacer: " + i["tarea"])
            if i["responsable"]:
                partes.append("a cargo: " + i["responsable"])
            if i.get("nota"):
                partes.append(i["nota"])
            lineas.append("- " + " | ".join(partes))
    if total == 0:
        lineas.append("Nada urgente en la planilla. Igual, mirá los plazos que no están cargados.")
    lineas.append("")
    lineas.append("Los vencimientos son los que cargaste: el programa no consulta el sistema judicial. "
                  "Los feriados provinciales sin verificar no se descuentan.")
    return "\n".join(lineas)


def parte_docx(grupos, destino, hoy=None):
    import docx
    from . import AUTOR
    d = docx.Document()
    d.core_properties.author = AUTOR
    d.core_properties.last_modified_by = AUTOR
    d.core_properties.comments = ""
    for linea in informe_parte(grupos, hoy).split("\n"):
        if linea and linea[0] != "-" and linea.upper() == linea:
            d.add_heading(linea.title(), level=2)
        else:
            d.add_paragraph(linea)
    d.save(destino)
    return destino


# ---------------------------------------------------------------- escritos cortos

H = "[COMPLETAR: {}]"

TIPOS = {
    "pronto_despacho": {
        "sumilla": "SOLICITA PRONTO DESPACHO",
        "pide": ["Que se provea el escrito presentado el {fecha_escrito}, con la urgencia que el trámite requiere."],
        "hechos": ["Que el {fecha_escrito} se presentó {que_se_presento}, sin que a la fecha se haya proveído.",
                   "Que el estado del trámite, sin resolución desde esa fecha, demora la definición de la causa."],
        "campos": ("fecha_escrito", "que_se_presento"),
    },
    "acompana": {
        "sumilla": "ACOMPAÑA DOCUMENTACIÓN",
        "pide": ["Que se tenga por acompañada la documentación y se la agregue a los autos."],
        "hechos": ["Que acompaño la siguiente documentación: {documentos}.",
                   "Que la acompaño para {para_que}."],
        "campos": ("documentos", "para_que"),
    },
    "prorroga": {
        "sumilla": "SOLICITA PRÓRROGA DE PLAZO",
        "pide": ["Que se conceda una prórroga de {dias_prorroga} días del plazo que vence el {vence}."],
        "hechos": ["Que el plazo para {accion} vence el {vence}.",
                   "Que no puedo cumplirlo en término por {motivo}.",
                   "Que el pedido se formula antes del vencimiento y no perjudica a ninguna de las partes."],
        "campos": ("accion", "vence", "motivo", "dias_prorroga"),
    },
    "copias": {
        "sumilla": "SOLICITA COPIAS CERTIFICADAS",
        "pide": ["Que se expidan, a mi costa, copias certificadas de {que_copias}."],
        "hechos": ["Que necesito copias certificadas de {que_copias} para {para_que}."],
        "campos": ("que_copias", "para_que"),
    },
    "autoriza": {
        "sumilla": "AUTORIZA",
        "pide": ["Que se tenga por autorizado a {autorizado} para examinar el expediente, retirar documentación "
                 "y diligenciar los oficios y cédulas que se libren."],
        "hechos": ["Que autorizo a {autorizado} a los fines indicados en el petitorio."],
        "campos": ("autorizado",),
    },
    "domicilio": {
        "sumilla": "CONSTITUYE DOMICILIO ELECTRÓNICO",
        "pide": ["Que se tenga por constituido el domicilio electrónico indicado."],
        "hechos": ["Que constituyo domicilio electrónico en {domicilio_electronico}, donde serán válidas las notificaciones."],
        "campos": ("domicilio_electronico",),
    },
}
COMUNES = ("organo", "caratula", "expediente", "compareciente", "caracter", "matricula")


def tipos_escrito():
    return {k: v["sumilla"].capitalize() for k, v in TIPOS.items()}


def _llenar(plantilla, datos, faltan):
    def rep(m):
        v = str(datos.get(m.group(1), "")).strip()
        if not v:
            faltan.append(m.group(1))
            return H.format(m.group(1).replace("_", " "))
        return v
    return re.sub(r"\{(\w+)\}", rep, plantilla)


def escrito_corto(tipo, datos, destino):
    """Arma un escrito de una página. Devuelve (ruta, lista de datos que faltaron)."""
    if tipo not in TIPOS:
        raise ValueError("Tipo desconocido. Opciones: " + ", ".join(sorted(TIPOS)))
    import docx
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt
    from . import AUTOR
    t, faltan = TIPOS[tipo], []
    d = docx.Document()
    st = d.styles["Normal"]
    st.font.name, st.font.size = "Times New Roman", Pt(12)
    for lado in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(d.sections[0], lado, Cm(2.5))
    d.core_properties.author = AUTOR
    d.core_properties.last_modified_by = AUTOR
    d.core_properties.comments = ""

    def parrafo(txt, negrita=False, centrado=False):
        p = d.add_paragraph()
        r = p.add_run(txt)
        r.bold = negrita
        p.paragraph_format.space_after = Pt(8)
        if centrado:
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        return p

    parrafo(t["sumilla"] + ".-", negrita=True, centrado=True)
    parrafo(_llenar("{organo}:", datos, faltan))
    parrafo(_llenar("{compareciente}, {caracter}, en autos \"{caratula}\", Expte. N° {expediente}, "
                    "a V.S. me presento y respetuosamente digo:", datos, faltan))
    romanos = ["I", "II", "III", "IV", "V"]
    for i, h in enumerate(t["hechos"]):
        parrafo(f"{romanos[i]}.- " + _llenar(h, datos, faltan))
    parrafo(f"{romanos[len(t['hechos'])]}.- Petitorio. Por lo expuesto, solicito:", negrita=False)
    for i, p in enumerate(t["pide"]):
        parrafo("ABCDE"[i] + ".- " + _llenar(p, datos, faltan))
    parrafo("Proveer de conformidad, SERÁ JUSTICIA.-")
    parrafo(_llenar("{compareciente}\nMat. {matricula}", datos, faltan), centrado=True)
    d.save(destino)
    return destino, sorted(set(faltan))


# ---------------------------------------------------------------- control antes de entregar

RASTROS = re.compile(r"(?i)\b(claude|chatgpt|gpt-?\d|openai|anthropic|gemini|copilot|grok|deepseek|"
                     r"como (?:un )?modelo de lenguaje|as an ai|lo siento, pero)\b")
PENDIENTE = re.compile(r"(?i)\[?\b(?:a verificar|verificar|completar|pendiente|revisar)\b\]?")
RAYAS = re.compile("[—«»]")


def control_salida(ruta, autor_esperado="", estilo_estricto=False):
    """Lista de (gravedad, texto) de lo que conviene resolver antes de entregar el archivo.

    Sin 'ALTA' el archivo puede salir; con alguna, no. 'estilo_estricto' agrega
    las rayas largas y las comillas angulares como baja (por si tu organismo las evita)."""
    H_ = []
    ext = os.path.splitext(ruta)[1].lower()
    texto = ""
    if ext == ".docx":
        import docx
        d = docx.Document(ruta)
        texto = "\n".join(p.text for p in d.paragraphs)
        for tabla in d.tables:
            for fila in tabla.rows:
                texto += "\n" + " ".join(c.text for c in fila.cells)
        cp = d.core_properties
        for etiqueta, v in (("Autor", cp.author), ("Último en modificar", cp.last_modified_by)):
            if v and autor_esperado and v.strip() != autor_esperado.strip():
                H_.append(("alta", f"{etiqueta} del archivo: '{v}'. Se esperaba '{autor_esperado}'. Usá la herramienta de limpiar."))
            elif v and not autor_esperado:
                H_.append(("baja", f"{etiqueta} del archivo: '{v}'. Mirá que sea el que querés mostrar."))
        if cp.comments:
            H_.append(("alta", "El archivo tiene una nota en las propiedades: " + cp.comments[:60]))
        with zipfile.ZipFile(ruta) as z:
            nombres = z.namelist()
            xml = z.read("word/document.xml").decode("utf8", "ignore")
        if any(n.startswith("word/comments") for n in nombres):
            H_.append(("alta", "Tiene comentarios al margen: quitalos o resolvelos antes de enviar."))
        if re.search(r"<w:(?:ins|del)\b", xml):
            H_.append(("alta", "Tiene cambios sin aceptar o rechazar (control de cambios)."))
        if "<w:vanish" in xml:
            H_.append(("alta", "Tiene texto oculto."))
    elif ext == ".pdf":
        from pypdf import PdfReader
        r = PdfReader(ruta)
        texto = "\n".join((p.extract_text() or "") for p in r.pages)
        meta = r.metadata or {}
        for k in ("/Author", "/Creator", "/Producer"):
            v = str(meta.get(k) or "")
            if v and RASTROS.search(v):
                H_.append(("alta", f"Los metadatos del PDF ({k}) mencionan una herramienta: '{v[:40]}'."))
            elif v and k == "/Author" and autor_esperado and v.strip() != autor_esperado.strip():
                H_.append(("media", f"Autor del PDF: '{v}'. Se esperaba '{autor_esperado}'."))
        if len(texto.strip()) < 40:
            H_.append(("media", "El PDF casi no tiene texto: si es un escaneo, no se puede buscar ni copiar."))
    else:
        raise ValueError("Solo Word (.docx) y PDF")

    for m in sorted(set(x.group(0) for x in RASTROS.finditer(texto)))[:5]:
        H_.append(("alta", f"El texto menciona '{m}': parece un rastro de una herramienta de IA."))
    huecos = sorted(set(re.findall(r"\[COMPLETAR[^\]]*\]|\{\{[^}]*\}\}|X{4,}|_{6,}", texto)))
    for h in huecos[:8]:
        H_.append(("alta", "Queda un hueco sin completar: " + (h if len(h) <= 120 else h[:117] + "...")))
    for m in PENDIENTE.finditer(texto):
        if m.group(0).startswith("[") or m.group(0).isupper():
            H_.append(("alta", f"Quedó una marca de pendiente: {m.group(0)}. Resolvela o sacala."))
            break
    for a in validar.revisar_texto(texto):
        if a.startswith("Queda un hueco"):
            continue
        H_.append(("media", a))
    if estilo_estricto and RAYAS.search(texto):
        H_.append(("baja", "Hay rayas largas o comillas angulares; reemplazalas por guion y comillas comunes."))
    orden = {"alta": 0, "media": 1, "baja": 2}
    return sorted(H_, key=lambda x: orden[x[0]])


def informe_salida(hallazgos):
    if not hallazgos:
        return "SALE: no encontré nada que frene la entrega. Igual, que lo lea quien lo firma."
    altas = [h for h in hallazgos if h[0] == "alta"]
    cab = ("NO SALE todavía: " + str(len(altas)) + " cosas graves.") if altas else "Puede salir, con avisos."
    return cab + "\n" + "\n".join(f"[{g}] {t}" for g, t in hallazgos)
