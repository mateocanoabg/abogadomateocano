"""Herramientas para quien redacta normas: leyes, decretos, resoluciones y ordenanzas.

- Texto ordenado: aplica una norma modificatoria ("Sustitúyese el artículo 5°...",
  "Incorpórase como artículo 5° bis...", "Derógase el artículo 7°") sobre el texto
  vigente y devuelve el texto actualizado, con una nota de qué cambió y por qué artículo.
- Cuadro comparativo: texto vigente y texto propuesto, artículo por artículo.
- Control de técnica legislativa: numeración, artículo de forma, remisiones internas,
  derogaciones genéricas, vigencia, autoridad de aplicación, reglamentación sin plazo,
  gasto sin financiamiento, plazos sin aclarar si son hábiles, partes del decreto.
- Observaciones en Word: texto observado en rojo y sugerencia en azul, y el texto limpio al final.
- Proyecto de ley, decreto, resolución u ordenanza armado desde los datos y el articulado.

Sin IA y sin internet. Ayuda a controlar: no reemplaza la lectura de quien firma.
"""

import datetime as dt
import re

# ---------------------------------------------------------------- artículos

SUFIJOS = ["bis", "ter", "quater", "quinquies", "sexies", "septies", "octies", "nonies", "decies"]
_ART = re.compile(
    r"(?im)^[ \t]*(?:ART[IÍ]CULO|ART\.)\s*(\d+)\s*[°º]?\s*(" + "|".join(SUFIJOS) + r")?\s*[°º]?\s*[\.\-:–—]+\s*")
_NUM_PALABRA = {"primero": 1, "segundo": 2, "tercero": 3, "cuarto": 4, "quinto": 5, "sexto": 6,
                "séptimo": 7, "septimo": 7, "octavo": 8, "noveno": 9, "décimo": 10, "decimo": 10}


def clave(numero, sufijo=""):
    return f"{int(numero)} {sufijo.lower()}".strip()


def _orden(k):
    n, _, s = k.partition(" ")
    return (int(n), SUFIJOS.index(s) + 1 if s in SUFIJOS else 0)


def etiqueta(k):
    n, _, s = k.partition(" ")
    return f"ARTÍCULO {n}°{(' ' + s) if s else ''}.-"


def articulos(texto):
    """Divide el texto en (encabezado, [(clave, texto del artículo sin el rótulo)]).

    El encabezado es lo que va antes del primer artículo (visto, considerando, fórmula).
    """
    texto = texto.replace("\r\n", "\n")
    marcas = list(_ART.finditer(texto))
    if not marcas:
        return texto.strip(), []
    salida = []
    for i, m in enumerate(marcas):
        fin = marcas[i + 1].start() if i + 1 < len(marcas) else len(texto)
        salida.append((clave(m.group(1), m.group(2) or ""), texto[m.end():fin].strip()))
    return texto[:marcas[0].start()].strip(), salida


def _numeros_citados(frase):
    """'los artículos 7° y 9°' -> ['7', '9']; 'artículo 5° bis' -> ['5 bis']; 'artículo quinto' -> ['5']."""
    res = []
    for m in re.finditer(r"(\d+)\s*[°º]?\s*(" + "|".join(SUFIJOS) + r")?\b", frase, re.I):
        res.append(clave(m.group(1), m.group(2) or ""))
    if not res:
        for palabra, n in _NUM_PALABRA.items():
            if re.search(rf"\b{palabra}\b", frase, re.I):
                res.append(str(n))
    return res


def _texto_entre_comillas(t):
    abre = re.search(r"[“\"«]", t)
    if not abre:
        return None
    cierres = [i for i, c in enumerate(t) if c in "”\"»"]
    cierres = [i for i in cierres if i > abre.start()]
    if not cierres:
        return None
    return t[abre.end():cierres[-1]].strip()


def _sin_rotulo(t):
    m = _ART.match(t.strip())
    return t.strip()[m.end():].strip() if m else t.strip()


# ---------------------------------------------------------------- texto ordenado

_VERBO = re.compile(r"(?i)\b(sustit[uú]y[eé]se|sustit[uú]yense|modif[ií]case|modif[ií]canse|reempl[aá]zase|"
                    r"incorp[oó]rase|incorp[oó]ranse|agr[eé]gase|der[oó]gase|der[oó]ganse|supr[ií]mese|supr[ií]mense|"
                    r"renum[eé]rase|renum[eé]ranse)\b")


def aplicar_modificaciones(texto_vigente, texto_modificatorio, nombre_modificatoria="la norma modificatoria"):
    """Devuelve (encabezado, artículos actualizados, notas, avisos).

    notas: {clave: "Sustituido por art. 1 de ..."} para poner al pie de cada artículo.
    avisos: lo que no se pudo aplicar o conviene mirar.
    """
    encabezado, base = articulos(texto_vigente)
    actual = dict(base)
    orden = [k for k, _ in base]
    notas, avisos = {}, []
    _, mods = articulos(texto_modificatorio)
    if not mods:
        avisos.append("La norma modificatoria no tiene artículos reconocibles (ARTÍCULO 1°.-).")
    tocados = {}
    for k_mod, cuerpo in mods:
        v = _VERBO.search(cuerpo)
        if not v:
            continue
        verbo = v.group(1).lower()
        if verbo.startswith("renum"):
            avisos.append(f"Art. {k_mod}: renumera artículos. El texto ordenado no renumera solo: revisalo a mano.")
            continue
        donde = cuerpo[v.end():]
        destino_txt = re.split(r"[“\"«:]", donde, maxsplit=1)[0]
        objetivos = []
        for m in re.finditer(r"(?i)\bart[ií]culos?\s+((?:\d+\s*[°º]?\s*(?:" + "|".join(SUFIJOS) +
                             r")?\s*[°º]?\s*(?:,|y|e|al)?\s*)+)", destino_txt):
            objetivos += _numeros_citados(m.group(1))
        ref = f"art. {k_mod} de {nombre_modificatoria}"
        if not objetivos:
            avisos.append(f"Art. {k_mod}: no encontré qué artículo modifica. Revisalo a mano.")
            continue
        for k in objetivos:
            if k in tocados:
                avisos.append(f"El artículo {k} se toca dos veces (art. {tocados[k]} y art. {k_mod}): queda el último.")
            tocados[k] = k_mod
        if verbo.startswith("supr"):
            quitar = _texto_entre_comillas(donde) or (re.search(r"'([^']+)'", donde) or [None, None])[1]
            for k in objetivos:
                if k not in actual or not quitar:
                    avisos.append(f"Art. {k_mod}: no pude aplicar la supresión en el artículo {k}. Revisalo a mano.")
                elif actual[k].count(quitar) != 1:
                    avisos.append(f"Art. {k_mod}: la expresión a suprimir aparece {actual[k].count(quitar)} veces "
                                  f"en el artículo {k}. Revisalo a mano.")
                else:
                    actual[k] = re.sub(r"\s{2,}", " ", actual[k].replace(quitar, "")).replace(" ,", ",").replace(" .", ".").strip()
                    notas[k] = f"Texto según {ref} (supresión)."
            continue
        if verbo.startswith("der"):
            for k in objetivos:
                if k not in actual:
                    avisos.append(f"Art. {k_mod}: deroga el artículo {k}, que no está en el texto vigente.")
                    continue
                actual[k] = "(Derogado.)"
                notas[k] = f"Derogado por {ref}."
            continue
        nuevo = _texto_entre_comillas(donde)
        if nuevo is None:
            avisos.append(f"Art. {k_mod}: no encontré el texto nuevo entre comillas.")
            continue
        partes = articulos(nuevo)[1] if _ART.search(nuevo) else [(objetivos[0], nuevo)]
        if len(partes) > 1 and len(objetivos) == 1:
            objetivos = [p[0] for p in partes]
        for i, k in enumerate(objetivos):
            texto_k = _sin_rotulo(partes[i][1] if i < len(partes) else nuevo)
            incorpora = verbo.startswith(("incorp", "agreg"))
            if incorpora and k in actual and actual[k] != "(Derogado.)":
                avisos.append(f"Art. {k_mod}: incorpora el artículo {k}, pero ese número ya existe. Mirá si es sustitución.")
            if not incorpora and k not in actual:
                avisos.append(f"Art. {k_mod}: sustituye el artículo {k}, que no está en el texto vigente. Se agrega igual.")
            if k not in actual:
                orden.append(k)
            actual[k] = texto_k
            notas[k] = f"{'Incorporado' if incorpora else 'Texto según'} {ref}."
    orden = sorted(set(orden), key=_orden)
    return encabezado, [(k, actual[k]) for k in orden], notas, avisos


def texto_plano(encabezado, arts, notas=None):
    notas = notas or {}
    partes = [encabezado] if encabezado else []
    for k, t in arts:
        partes.append(f"{etiqueta(k)} {t}" + (f"\n[{notas[k]}]" if k in notas else ""))
    return "\n\n".join(partes)


# ---------------------------------------------------------------- cuadro comparativo

def cuadro(texto_vigente, texto_propuesto):
    """Filas (clave, vigente, propuesto, estado) para todos los artículos de las dos versiones."""
    _, a = articulos(texto_vigente)
    _, b = articulos(texto_propuesto)
    da, db = dict(a), dict(b)
    filas = []
    for k in sorted(set(da) | set(db), key=_orden):
        va, vb = da.get(k, ""), db.get(k, "")
        if va and not vb:
            estado = "se quita"
        elif vb and not va:
            estado = "nuevo"
        elif " ".join(va.split()) == " ".join(vb.split()):
            estado = "sin cambios"
        elif vb.strip() == "(Derogado.)":
            estado = "derogado"
        else:
            estado = "modificado"
        filas.append((k, va, vb, estado))
    return filas


def _documento(horizontal=False):
    from docx import Document
    from docx.enum.section import WD_ORIENT
    from docx.shared import Cm, Pt

    from . import AUTOR
    d = Document()
    st = d.styles["Normal"]
    st.font.name = "Arial"
    st.font.size = Pt(11)
    s = d.sections[0]
    if horizontal:
        s.orientation = WD_ORIENT.LANDSCAPE
        s.page_width, s.page_height = s.page_height, s.page_width
    for lado in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(s, lado, Cm(2))
    d.core_properties.author = AUTOR
    d.core_properties.last_modified_by = AUTOR
    d.core_properties.comments = ""
    return d


def cuadro_docx(filas, destino, titulo="Cuadro comparativo", solo_cambios=False):
    from docx.shared import Pt, RGBColor
    d = _documento(horizontal=True)
    d.add_heading(titulo, level=1)
    cambios = [f for f in filas if f[3] != "sin cambios"]
    d.add_paragraph(f"{len(cambios)} artículos con cambios de {len(filas)}.")
    tabla = d.add_table(rows=1, cols=3)
    tabla.style = "Table Grid"
    for c, t in zip(tabla.rows[0].cells, ("Artículo", "Texto vigente", "Texto propuesto")):
        c.text = t
        c.paragraphs[0].runs[0].bold = True
    for k, va, vb, estado in filas:
        if solo_cambios and estado == "sin cambios":
            continue
        celdas = tabla.add_row().cells
        celdas[0].text = f"{etiqueta(k)[:-2]}\n({estado})"
        celdas[1].text = va or "(no existe)"
        celdas[2].text = vb or "(se quita)"
        if estado != "sin cambios":
            for r in celdas[2].paragraphs[0].runs:
                r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x9F)
        for c in celdas:
            for p in c.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(10)
    d.save(destino)
    return destino


def texto_ordenado_docx(encabezado, arts, notas, destino, titulo="Texto ordenado"):
    from docx.shared import Pt
    d = _documento()
    d.add_heading(titulo, level=1)
    d.add_paragraph("Texto de trabajo armado con abogadomateocano. Cotejar con la publicación oficial "
                    "antes de citarlo.").runs[0].italic = True
    if encabezado:
        d.add_paragraph(encabezado)
    for k, t in arts:
        p = d.add_paragraph()
        p.add_run(etiqueta(k) + " ").bold = True
        p.add_run(t)
        if k in notas:
            n = d.add_paragraph().add_run(f"[{notas[k]}]")
            n.italic = True
            n.font.size = Pt(9)
    d.save(destino)
    return destino


# ---------------------------------------------------------------- técnica legislativa

FORMA = re.compile(r"(?i)comun[ií]quese|publ[ií]quese|reg[ií]strese|d[eé]se al registro|arch[ií]vese|notif[ií]quese")
_PLAZO_DIAS = re.compile(r"(?i)\b(\d+|[a-zé]+)\s*(?:\(\d+\)\s*)?d[ií]as\b(?!\s*(?:h[aá]biles|corridos|naturales|calendario))")


def _arts_con_texto(texto):
    enc, arts = articulos(texto)
    return enc, arts, {k: t for k, t in arts}


def controlar_norma(texto, tipo="", hoy=None):
    """Lista de avisos (clave del artículo o '', gravedad, texto, sugerencia).

    tipo: ley, decreto, resolucion, ordenanza o vacío (se adivina).
    """
    hoy = hoy or dt.date.today()
    enc, arts, por_clave = _arts_con_texto(texto)
    av = []

    def a(k, grav, t, sug=""):
        av.append((k, grav, t, sug))

    bajo = texto.lower()
    if not tipo:
        tipo = ("ley" if "fuerza de ley" in bajo else "decreto" if re.search(r"\bdecreta\s*:", bajo)
                else "ordenanza" if "ordena" in bajo and "ordenanza" in bajo else "resolucion" if "resuelve" in bajo else "")
    if not arts:
        return [("", "alta", "No encontré artículos (ARTÍCULO 1°.-).", "Numerá el articulado.")]
    if re.search(r"\[COMPLETAR|\.{5,}|_{5,}", texto):
        a("", "alta", "Quedan partes sin completar ([COMPLETAR], puntos o rayas).", "Completalas antes de firmar.")

    # numeración
    vistos = []
    for k, _ in arts:
        if k in vistos:
            a(k, "alta", f"El artículo {k} está repetido.", "Renumerá.")
        vistos.append(k)
    nums = [int(k.split()[0]) for k in vistos if " " not in k]
    for x, y in zip(nums, nums[1:]):
        if y != x + 1 and y != x:
            a(str(y), "media", f"Salto de numeración: del {x} al {y}.", "Correlativos: sin saltos ni números repetidos.")
    if nums and nums[0] != 1:
        a(str(nums[0]), "media", f"El articulado empieza en el {nums[0]}.", "Empezá en el artículo 1°.")

    # partes según el tipo
    if tipo in ("decreto", "resolucion"):
        for parte, sug in (("visto", "Agregá el VISTO."), ("considerando", "Agregá el CONSIDERANDO.")):
            if not re.search(rf"(?i)\b{parte}\b", enc):
                a("", "media", f"No encontré el {parte.upper()}.", sug)
        if not re.search(r"(?i)por ello", enc):
            a("", "baja", "Falta la fórmula 'Por ello,' antes de la parte dispositiva.", "")
        cons = re.split(r"(?i)considerando\s*:?", enc, maxsplit=1)
        if len(cons) > 1:
            for linea in cons[1].split("\n"):
                l2 = linea.strip()
                if len(l2) > 30 and not re.match(r"(?i)(que|por ello|el gobernador|la gobernadora|el intendente|la intendenta|el ministro|la ministra|el presidente|la presidenta|el secretario|la secretaria|decreta|resuelve)", l2) \
                        and not l2.isupper():
                    a("", "baja", f"Considerando que no empieza con 'Que': '{l2[:60]}...'", "Cada considerando empieza con 'Que'.")
                    break
        if not re.search(r"(?i)(norma|ley|decreto|constituci[oó]n|art[ií]culo).{0,80}(facultad|atribuci|competencia|conferid)|"
                         r"(facultad|atribuci|competencia|conferid).{0,120}(ley|decreto|constituci[oó]n|art)", enc):
            a("", "media", "No encontré la norma que da competencia a quien firma.",
              "Agregá un considerando: 'Que la presente se dicta en uso de las facultades conferidas por ...'.")
    if tipo == "ley" and "fuerza de ley" not in bajo:
        a("", "baja", "Falta la fórmula de sanción ('sanciona con fuerza de ley').", "")

    # artículo de forma
    ultimo_k, ultimo_t = arts[-1]
    if not FORMA.search(ultimo_t):
        a(ultimo_k, "media", "El último artículo no es de forma (comuníquese, publíquese, regístrese).",
          "Agregá un artículo final: 'Comuníquese, publíquese, dése al Registro Oficial y archívese.'")
    elif len(ultimo_t.split()) > 40:
        a(ultimo_k, "baja", "El artículo de forma tiene contenido de fondo.", "Dejá el de forma solo.")

    claves = set(por_clave)
    for k, t in arts:
        # remisiones internas
        for m in re.finditer(r"(?i)\bart[ií]culos?\s+((?:\d+\s*[°º]?\s*(?:bis|ter)?\s*(?:,|y|al|a)?\s*)+)", t):
            despues = t[m.end():m.end() + 60].lower()
            if re.match(r"\s*(?:,\s*)?(?:inc\.?|inciso)?.{0,15}(de la|del|de los|de esta|de este)\s+"
                         r"(ley|decreto|resoluci|ordenanza|c[oó]digo|constituci|anexo|reglamento|convenio|n[°º])", despues) \
                    and not re.match(r"\s*(?:de la|de)\s+(presente|esta)", despues):
                continue
            for n in _numeros_citados(m.group(1)):
                if n not in claves:
                    a(k, "alta", f"Remite al artículo {n}, que no existe en este texto.",
                      "Corregí la remisión o aclará de qué norma es el artículo.")
        # derogación genérica
        if re.search(r"(?i)der[oó]g(?:a|ue)se\s+toda\s+(?:norma|disposici)|toda\s+norma\s+que\s+se\s+oponga"
                     r"|en\s+todo\s+(?:lo\s+)?(?:cuanto\s+)?(?:que\s+)?se\s+oponga", t):
            a(k, "media", "Derogación genérica ('toda norma que se oponga').",
              "Derogá en forma expresa: número de norma y artículos. La genérica deja dudas sobre qué sigue vigente.")
        # modifica sin texto nuevo
        if _VERBO.search(t) and re.search(r"(?i)sustit|modif|incorp|agreg|reempl", t) and _texto_entre_comillas(t) is None:
            a(k, "media", "Modifica o incorpora sin transcribir el texto nuevo entre comillas.",
              "Transcribí el artículo completo como queda, entre comillas.")
        # fórmula imprecisa
        if re.search(r"(?i)\bmodif[ií]c(?:a|a)n?se\b", t):
            a(k, "baja", "Usa 'Modifícase', que no dice si cambia el texto entero, agrega o quita.",
              "Usá 'Sustitúyese' (reemplaza el texto entero), 'Incorpórase' (agrega) o 'Suprímese' (quita una parte).")
        # y/o
        if re.search(r"\by/o\b", t, re.I):
            a(k, "baja", "Usa 'y/o'.", "Elegí 'y' u 'o'; si son las dos, 'o ambos'.")
        # plazos sin aclarar
        for m in _PLAZO_DIAS.finditer(t):
            if not re.search(r"(?i)h[aá]biles|corridos", t[max(0, m.start() - 60):m.end() + 40]):
                a(k, "baja", f"Plazo en días sin aclarar si son hábiles o corridos ('{m.group(0)}').",
                  "Aclará 'días hábiles' o 'días corridos'.")
                break
        # reglamentación sin plazo
        if re.search(r"(?i)reglamentar[aá]|reglamentaci[oó]n", t) and not re.search(
                r"(?i)(dentro|plazo|t[eé]rmino)\s+de\s+(los\s+)?\S+\s*(\(\d+\)\s*)?(d[ií]as|meses)", t):
            a(k, "baja", "Ordena reglamentar sin plazo.", "Fijá un plazo: 'dentro de los noventa (90) días'.")
        # remisiones relativas
        if re.search(r"(?i)\bart[ií]culo\s+(anterior|siguiente|precedente)\b", t):
            a(k, "media", "Remite al 'artículo anterior' o 'siguiente'.",
              "Remití con número de artículo: si se renumera, la remisión relativa queda mal.")
        # verbos en futuro u obligación con 'deberá'
        fut = re.findall(r"(?i)\b\w+(?:ar|er|ir)[aá]n?\b", t)
        fut = [f for f in fut if f.lower().endswith(("ará", "erá", "irá", "arán", "erán", "irán"))]
        if len(fut) >= 2:
            a(k, "baja", f"Verbos en futuro ({', '.join(sorted(set(fut))[:4])}).",
              "En las normas se usa el presente: 'la autoridad otorga', no 'otorgará'.")
        # motivos dentro del artículo
        if re.search(r"(?i)\b(toda vez que|atento a que|teniendo en cuenta que|en virtud de que|dado que|considerando que)\b", t):
            a(k, "baja", "El artículo da motivos ('toda vez que', 'atento a que').",
              "Los motivos van en los considerandos o en los fundamentos; el artículo solo manda.")
        # declamativo
        if re.search(r"(?i)\b(reconoce|destaca|valora|celebra)\s+(la|el)\s+(importancia|valor|rol|trascendencia)", t):
            a(k, "baja", "Artículo declamativo: no manda nada.", "Decí qué obligación o derecho crea, o sacalo.")
        # montos fijos en pesos
        if re.search(r"\$\s?\d", t) and re.search(r"(?i)multa|tasa|arancel|canon|subsidio|beneficio|tope|monto", t):
            a(k, "baja", "Monto fijo en pesos.",
              "Mejor en una unidad que se actualiza (módulo, JUS, unidad tributaria) para no tener que reformar la norma.")
        # sanciones sin procedimiento
        if re.search(r"(?i)\b(multa|sanci[oó]n|clausura|inhabilitaci)", t) and not re.search(
                r"(?i)procedimiento|descargo|defensa|recurso|autoridad de aplicaci", texto):
            a(k, "media", "Prevé sanciones sin procedimiento ni derecho de defensa.",
              "Indicá quién sanciona, el procedimiento con descargo y el recurso.")
        # anexos citados
        for m in re.finditer(r"(?i)\banexo\s+([IVX]{1,4}|[A-Z]|\d{1,2})\b", t):
            if len(re.findall(rf"(?i)\banexo\s+{re.escape(m.group(1))}\b", texto)) < 2:
                a(k, "baja", f"Cita el Anexo {m.group(1)}: verificá que esté agregado e identificado.", "")
                break
        # artículos muy largos
        if len(t.split()) > 180:
            a(k, "baja", f"Artículo largo ({len(t.split())} palabras).", "Dividí en incisos o en varios artículos.")
        # normas citadas sin número
        if re.search(r"(?i)\b(ley|decreto)\s+n[°º.]?\s*(?:[,;.]|$)", t):
            a(k, "media", "Cita una norma sin número.", "Completá el número.")
        for m in re.finditer(r"(?i)\bdecreto\s+(?:acuerdo\s+)?n?[°º.]?\s*(\d{1,5})\b(?!\s*/\s*\d)", t):
            if not re.match(r"\s*(?:de|del)\s+(?:fecha|\d)", t[m.end():m.end() + 15]):
                a(k, "baja", f"Decreto {m.group(1)} citado sin año.", "Citá número y año (Decreto 123/2026).")
                break
        # retroactividad
        for m in re.finditer(r"(?i)a partir del?\s+(?:d[ií]a\s+)?(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})", t):
            try:
                f = dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
            except ValueError:
                continue
            if f < hoy:
                a(k, "media", f"Rige desde una fecha pasada ({f:%d/%m/%Y}).",
                  "Fundá la retroactividad en los considerandos o fijá la vigencia desde la publicación.")

    # todo el texto
    if not re.search(r"(?i)vigencia|entrar[aá] en vigor|regir[aá]|a partir de (?:su|la) (?:publicaci|sanci|promulgaci|fecha)", texto) \
            and tipo in ("ley", "ordenanza"):
        a("", "baja", "No dice desde cuándo rige.",
          "Si no lo dice, rige a los ocho días de su publicación (art. 5 del Código Civil y Comercial). Si querés otra fecha, decilo.")
    crea = re.search(r"(?i)\bcr[eé](?:a|e)se\b|\bcr[eé]anse\b|\binst[ií]t[uú]yese\b|\bestabl[eé]cese el (?:r[eé]gimen|programa)", texto)
    if crea and tipo in ("ley", "ordenanza", "decreto"):
        if not re.search(r"(?i)autoridad de aplicaci[oó]n", texto):
            a("", "media", "Crea un régimen, programa u organismo sin autoridad de aplicación.",
              "Designá la autoridad de aplicación.")
        if re.search(r"(?i)\b(fondo|programa|subsidio|pensi[oó]n|beneficio|cargo|organismo|registro|consejo|comisi[oó]n)\b", texto[crea.start():]) \
                and not re.search(r"(?i)presupuest|partida|financ|recursos|imputar|imput[aá]|gasto", texto):
            a("", "media", "Crea algo que puede generar gasto y no dice cómo se paga.",
              "Indicá el financiamiento (partida o recursos) o aclará que no genera gasto.")
    return av


def informe_norma(avisos):
    if not avisos:
        return "Sin observaciones de técnica legislativa."
    orden = {"alta": 0, "media": 1, "baja": 2}
    lineas = [f"{len(avisos)} observaciones de técnica legislativa:"]
    for k, g, t, s in sorted(avisos, key=lambda x: (orden.get(x[1], 3), _orden(x[0]) if x[0] else (0, 0))):
        donde = f"Art. {k}: " if k else ""
        lineas.append(f"[{g}] {donde}{t}" + (f" -> {s}" if s else ""))
    return "\n".join(lineas)


def observaciones_docx(texto, avisos, destino, titulo="Observaciones al proyecto"):
    """Word con cada artículo; debajo, en rojo, lo observado y en azul la sugerencia. Al final, el texto limpio."""
    from docx.shared import Pt, RGBColor
    rojo, azul = RGBColor(0xB3, 0x26, 0x1E), RGBColor(0x1F, 0x3A, 0x9F)
    d = _documento()
    d.add_heading(titulo, level=1)
    d.add_paragraph(f"{len(avisos)} observaciones. En rojo, lo observado; en azul, la sugerencia.")
    enc, arts, _ = _arts_con_texto(texto)

    def poner(lista):
        for _, g, t, s in lista:
            r = d.add_paragraph().add_run(f"Observación ({g}): {t}")
            r.italic, r.font.color.rgb, r.font.size = True, rojo, Pt(10)
            if s:
                r2 = d.add_paragraph().add_run(f"Sugerencia: {s}")
                r2.font.color.rgb, r2.font.size = azul, Pt(10)

    generales = [x for x in avisos if not x[0]]
    if generales:
        d.add_heading("Observaciones generales", level=2)
        poner(generales)
    d.add_heading("Articulado", level=2)
    if enc:
        d.add_paragraph(enc)
    for k, t in arts:
        p = d.add_paragraph()
        p.add_run(etiqueta(k) + " ").bold = True
        p.add_run(t)
        poner([x for x in avisos if x[0] == k])
    d.add_page_break()
    d.add_heading("Texto limpio", level=2)
    for linea in texto.replace("\r\n", "\n").split("\n"):
        if linea.strip():
            d.add_paragraph(linea.strip())
    d.save(destino)
    return destino


# ---------------------------------------------------------------- proyectos

FORMULAS = {
    "ley": ("EL SENADO Y LA CÁMARA DE DIPUTADOS (o LA LEGISLATURA) DE LA PROVINCIA DE {jurisdiccion}\n"
            "SANCIONAN CON FUERZA DE LEY:", "Comuníquese al Poder Ejecutivo."),
    "decreto": ("{autoridad}\nDECRETA:", "Comuníquese, publíquese, dése al Registro Oficial y archívese."),
    "resolucion": ("{autoridad}\nRESUELVE:", "Comuníquese, notifíquese y archívese."),
    "ordenanza": ("EL CONCEJO DELIBERANTE DE {jurisdiccion}\nSANCIONA CON FUERZA DE ORDENANZA:",
                  "Comuníquese al Departamento Ejecutivo, publíquese y archívese."),
}


def proyecto_docx(tipo, datos, destino):
    """Arma el proyecto. datos: titulo, jurisdiccion, autoridad, visto, considerandos (uno por línea),
    norma_competencia, articulado (un artículo por línea, sin número), fundamentos (para ley u ordenanza)."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    if tipo not in FORMULAS:
        raise ValueError(f"Tipo de norma: {', '.join(FORMULAS)}")
    d = _documento()
    centro = WD_ALIGN_PARAGRAPH.CENTER
    if datos.get("lugar_fecha"):
        d.add_paragraph(datos["lugar_fecha"]).alignment = WD_ALIGN_PARAGRAPH.RIGHT
    t = d.add_paragraph()
    t.add_run(f"PROYECTO DE {tipo.upper().replace('RESOLUCION', 'RESOLUCIÓN')}").bold = True
    t.alignment = centro
    if datos.get("titulo"):
        d.add_paragraph(datos["titulo"]).alignment = centro
    if tipo in ("decreto", "resolucion"):
        d.add_paragraph().add_run("VISTO:").bold = True
        d.add_paragraph(datos.get("visto") or "[COMPLETAR: expediente y objeto]")
        d.add_paragraph().add_run("CONSIDERANDO:").bold = True
        for c in [x.strip() for x in (datos.get("considerandos") or "").split("\n") if x.strip()] or ["[COMPLETAR]"]:
            d.add_paragraph(c if c.lower().startswith("que") else "Que " + c[0].lower() + c[1:])
        d.add_paragraph("Que la presente se dicta en uso de las facultades conferidas por "
                        f"{datos.get('norma_competencia') or '[COMPLETAR: norma de competencia]'}.")
        d.add_paragraph("Por ello,")
    cabeza, forma = FORMULAS[tipo]
    for linea in cabeza.format(jurisdiccion=(datos.get("jurisdiccion") or "[COMPLETAR]").upper(),
                               autoridad=(datos.get("autoridad") or "[COMPLETAR: cargo de quien firma]").upper()).split("\n"):
        p = d.add_paragraph()
        p.add_run(linea).bold = True
        p.alignment = centro
    lineas = [x.strip() for x in (datos.get("articulado") or "").split("\n") if x.strip()]
    lineas = [_sin_rotulo(x) for x in lineas if not FORMA.search(x) or len(x.split()) > 12]
    for i, art in enumerate(lineas + [forma], 1):
        p = d.add_paragraph()
        p.add_run(f"ARTÍCULO {i}°.- ").bold = True
        p.add_run(art)
    if tipo in ("ley", "ordenanza") and datos.get("fundamentos"):
        d.add_page_break()
        d.add_heading("FUNDAMENTOS", level=2)
        for par in [x.strip() for x in datos["fundamentos"].split("\n") if x.strip()]:
            d.add_paragraph(par)
    d.save(destino)
    return destino


LISTA_DE_CONTROL = [
    "¿Hace falta una ley, o alcanza con un decreto o una resolución?",
    "¿La jurisdicción tiene competencia en la materia (no invade lo nacional ni lo municipal)?",
    "¿Se revisó en el digesto qué normas vigentes tocan el tema?",
    "¿El título dice lo que la norma hace y usa sus mismas palabras?",
    "¿El artículo 1 fija un objeto concreto y verificable?",
    "¿Las definiciones son pocas y no contienen obligaciones?",
    "¿Hay autoridad de aplicación, con nombre estable ('o el organismo que la reemplace') y funciones claras?",
    "¿Cada artículo trata un solo tema y manda algo?",
    "¿Los verbos están en presente y se sabe quién es el obligado?",
    "¿Los plazos dicen hábiles o corridos y desde cuándo corren?",
    "¿Las sanciones tienen conducta, escala, órgano y procedimiento con defensa?",
    "¿Está previsto el financiamiento, con partida o fuente?",
    "¿Las derogaciones y modificaciones son expresas, con número de norma y artículo, y transcriben el texto completo?",
    "¿Hay disposiciones transitorias para lo que está en trámite?",
    "¿Las remisiones internas apuntan al artículo correcto después de renumerar?",
    "¿Los anexos están citados en el articulado e identificados?",
    "¿Invita a adherir a los municipios, si toca materia local?",
    "¿Los fundamentos o el mensaje explican problema, competencia, costo y antecedentes, y coinciden con el articulado?",
]


def leer_texto(ruta):
    from . import extraer
    return "\n".join(p.texto for p in extraer.leer(ruta))
