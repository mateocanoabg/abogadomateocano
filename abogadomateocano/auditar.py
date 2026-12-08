"""Auditoría de un expediente completo: cruza los datos entre todos sus documentos.

Nació de revisar cientos de expedientes reales de contrataciones: los errores que más
se repiten no están en un documento sino ENTRE documentos. Por ejemplo:

- el CUIT del acta no es el de la constancia fiscal (un dígito cambiado que se arrastra
  al proyecto, al dictamen y a la resolución);
- el monto de un documento tiene tres ceros de más;
- actos de este año con fechas del año pasado (plantilla vieja);
- el mismo artículo citado con dos incisos distintos para el mismo trámite;
- un proyecto de adjudicación con texto de llamado;
- persona jurídica sin estatuto ni poder agregados;
- la ley impositiva o la norma anual del año anterior;
- documentos que el tipo de trámite exige y no aparecen.

Sin IA y sin internet. Cada hallazgo dice archivo y página. Son indicios a verificar:
un hallazgo no prueba un error, indica dónde mirar.
"""

import collections
import csv
import datetime as dt
import os
import re

import yaml

from . import extraer, patrones, textos, validar

RAIZ = os.path.join(os.path.dirname(__file__), "..")


def _yaml(nombre):
    for c in (os.path.join(os.getcwd(), "recetas", nombre), os.path.join(RAIZ, "recetas", nombre)):
        if os.path.exists(c):
            with open(c, encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
    return {}


def _digitos(c):
    return re.sub(r"\D", "", c)


def _parecidos(a, b):
    """Dos CUIT de 11 dígitos que difieren en uno o dos dígitos (o en dos dígitos vecinos cambiados)."""
    if len(a) != 11 or len(b) != 11 or a == b:
        return False
    return sum(x != y for x, y in zip(a, b)) <= 2


class Hallazgo:
    def __init__(self, gravedad, tipo, texto, origenes=()):
        self.gravedad, self.tipo, self.texto, self.origenes = gravedad, tipo, texto, list(origenes)

    def fila(self):
        return [self.gravedad, self.tipo, self.texto, "; ".join(self.origenes[:6])]


def auditar(rutas, tramite="", anio=None, dias_constancia=30, usar_ocr=True):
    """Devuelve la lista de hallazgos ordenada por gravedad."""
    paginas = extraer.leer_varios(rutas, usar_ocr=usar_ocr)
    H = []
    todo = "\n".join(p.texto for p in paginas)
    bajo = todo.lower()

    # ---- CUIT entre documentos
    vistos = collections.defaultdict(list)
    for p in paginas:
        for c in patrones.buscar("cuit", p.texto, todos=True):
            vistos[_digitos(c)].append(p.origen)
    claves = sorted(vistos)
    for i, a in enumerate(claves):
        for b in claves[i + 1:]:
            if _parecidos(a, b):
                va, vb = validar.cuit_valido(a), validar.cuit_valido(b)
                malo = a if not va and vb else b if va and not vb else None
                txt = f"Dos CUIT casi iguales: {a} ({len(vistos[a])} veces) y {b} ({len(vistos[b])} veces)."
                if malo:
                    txt += f" El {malo} tiene el dígito verificador mal: probable error de tipeo que se arrastró."
                H.append(Hallazgo("alta", "CUIT distinto entre documentos", txt, vistos[a][:3] + vistos[b][:3]))
    for c, donde in vistos.items():
        if not validar.cuit_valido(c) and not any(_parecidos(c, o) for o in vistos if o != c):
            H.append(Hallazgo("alta", "CUIT inválido", f"CUIT {c}: el dígito verificador no coincide.", donde))

    # ---- montos: tres ceros de más o de menos, y montos totales distintos
    montos = collections.defaultdict(list)
    for p in paginas:
        for m in patrones.buscar("monto", p.texto, todos=True):
            v = textos.monto_a_numero(m)
            if v and v >= 1000:
                montos[round(v, 2)].append(p.origen)
    valores = sorted(montos)
    for v in valores:
        for f in (10, 100, 1000):
            w = round(v * f, 2)
            if w in montos:
                H.append(Hallazgo("alta", "Monto con ceros de más o de menos",
                                  f"{textos.formatear_monto(v)} y {textos.formatear_monto(w)} (x{f}): "
                                  "mirá si es el mismo monto mal escrito.", montos[v][:3] + montos[w][:3]))
    totales = collections.defaultdict(list)
    for p in paginas:
        for m in re.finditer(r"(?i)(?:monto\s+total|suma\s+(?:total\s+)?de|importe\s+total|total\s+de)\D{0,40}?(\$\s?[\d.,]+)", p.texto):
            v = textos.monto_a_numero(m.group(1))
            if v and v >= 1000:
                totales[round(v, 2)].append(p.origen)
    if len(totales) > 1:
        partes = [f"{textos.formatear_monto(v)} ({len(o)} veces)" for v, o in sorted(totales.items())]
        H.append(Hallazgo("media", "Montos totales distintos",
                          "El expediente dice montos totales distintos: " + ", ".join(partes) +
                          ". Puede ser correcto (presupuestos, cuotas, ampliaciones): verificá cuál vale.",
                          [o for v in totales.values() for o in v[:2]]))

    # ---- montos en letras contra números (por página, con origen)
    for p in paginas:
        for a in validar.revisar_texto(p.texto):
            if a.startswith("Monto:"):
                H.append(Hallazgo("alta", "Monto en letras distinto", a, [p.origen]))

    # ---- año del trámite y fechas del año anterior
    anios = collections.Counter()
    for p in paginas:
        for f in patrones.buscar("fecha", p.texto, todos=True) + patrones.buscar("fecha_larga", p.texto, todos=True):
            d = textos.leer_fecha(f)
            if d and 2000 < d.year < 2100:
                anios[d.year] += 1
    anio = anio or (max(anios) if anios else dt.date.today().year)
    for p in paginas:
        for m in re.finditer(r"(?i)\b(?:a\s+los\s+\d{1,2}\s+d[ií]as\s+del\s+mes\s+de\s+[a-z]+\s+de(?:l)?\s+|"
                             r"(?:catamarca|ciudad|provincia)[^,\n]{0,40},\s*\d{1,2}\s+de\s+[a-z]+\s+de(?:l)?\s+)(\d{4})", p.texto):
            if int(m.group(1)) == anio - 1:
                H.append(Hallazgo("media", "Año del año anterior",
                                  f"Acto fechado en {m.group(1)} dentro de un trámite de {anio}: '{m.group(0)[:70]}'. "
                                  "Suele ser plantilla vieja.", [p.origen]))

    # ---- norma anual del año que no corresponde (ley impositiva, módulo, etc.)
    normas = _yaml("normas_anuales.yaml")
    for regla in normas.get("normas", []) if isinstance(normas, dict) else []:
        por_anio = {int(k): str(v) for k, v in (regla.get("por_anio") or {}).items()}
        buena = por_anio.get(anio)
        if not buena:
            continue
        for a2, numero in por_anio.items():
            if a2 == anio:
                continue
            patron = rf"(?i)\bley\s*(?:n[°º.]?\s*)?{re.escape(numero[:-3])}\.?{re.escape(numero[-3:])}\b"
            for p in paginas:
                if re.search(patron, p.texto):
                    aviso = "" if regla.get("verificado") else " (tabla A VERIFICAR con el texto oficial)"
                    H.append(Hallazgo("media", "Norma anual de otro año",
                                      f"Cita la Ley {numero} ({regla.get('nombre', 'norma anual')} {a2}) en un trámite de "
                                      f"{anio}: la de {anio} es la Ley {buena}{aviso}.", [p.origen]))
                    break

    # ---- mismo artículo con incisos distintos
    for p in paginas:
        citas = collections.defaultdict(set)
        for m in re.finditer(r"(?i)\bart(?:[ií]culo|\.)\s*(\d{1,4})\s*[°º]?\s*,?\s*inc(?:iso|\.)?\s*([a-zñ]|\d{1,2})\s*\)?"
                             r"[^\n]{0,40}?(?:de\s+la\s+)?ley\s*(?:n[°º.]?\s*)?([\d.]{3,6})", p.texto):
            citas[(m.group(1), m.group(3).replace(".", ""))].add(m.group(2).lower())
        for (art, ley), incs in citas.items():
            if len(incs) > 1:
                H.append(Hallazgo("alta", "Mismo artículo con incisos distintos",
                                  f"Art. {art} de la Ley {ley} citado con los incisos {', '.join(sorted(incs))} en el "
                                  "mismo documento: cada encuadre tiene un solo inciso.", [p.origen]))

    # ---- llamado contra adjudicación
    for p in paginas:
        t = p.texto.lower()
        if re.search(r"adjud[ií]case|adjudicar\b|adjudicaci[oó]n\s+de", t) and re.search(r"ll[aá]mase\s+a|ll[aá]mese\s+a|f[ií]jase\s+(?:el\s+)?(?:d[ií]a|fecha)\s+de\s+apertura", t):
            H.append(Hallazgo("alta", "Llamado y adjudicación mezclados",
                              "El mismo documento adjudica y a la vez llama o fija apertura: texto de otra etapa copiado.",
                              [p.origen]))

    # ---- tilde invertida
    for p in paginas:
        malas = sorted(set(re.findall(r"\b\w*[ÀÈÌÒÙàèìòù]\w*\b", p.texto)))
        if malas:
            H.append(Hallazgo("baja", "Tilde invertida",
                              "Palabras con tilde al revés: " + ", ".join(malas[:8]) + " (en castellano la tilde es ´).",
                              [p.origen]))

    # ---- persona jurídica sin personería
    pj = re.search(r"\b(S\.\s?A\.(?:\s?S\.)?|S\.\s?R\.\s?L\.|SRL|SAS|S\.\s?A\.\s?U\.|asociaci[oó]n civil|fundaci[oó]n|cooperativa)\b",
                   todo, re.I)
    if pj and not re.search(r"(?i)estatuto|contrato social|acta\s+de\s+designaci|acta\s+de\s+asamblea|poder\s+(?:general|especial)|"
                            r"personer[ií]a\s+(?:jur[ií]dica\s+)?acreditad|inscripci[oó]n\s+en\s+(?:la\s+)?(?:inspecci|igj|registro p)", todo):
        H.append(Hallazgo("media", "Personería sin acreditar",
                          f"Interviene una persona jurídica ('{pj.group(0)}') y no encontré estatuto, contrato social, "
                          "acta de designación ni poder de quien firma.", []))

    # ---- constancia fiscal vieja
    fechas_actos = []
    for p in paginas:
        for f in patrones.buscar("fecha", p.texto, todos=True) + patrones.buscar("fecha_larga", p.texto, todos=True):
            d = textos.leer_fecha(f)
            if d and d.year in (anio, anio - 1):
                fechas_actos.append(d)
    ultimo = max(fechas_actos) if fechas_actos else None
    for p in paginas:
        if re.search(r"(?i)constancia\s+de\s+inscripci[oó]n|constancia\s+de\s+opci[oó]n|monotributo", p.texto):
            fs = [textos.leer_fecha(f) for f in patrones.buscar("fecha", p.texto, todos=True)]
            fs = [f for f in fs if f]
            if fs and ultimo and (ultimo - max(fs)).days > dias_constancia:
                H.append(Hallazgo("media", "Constancia fiscal vieja",
                                  f"La constancia más nueva es del {max(fs):%d/%m/%Y} y el último acto del {ultimo:%d/%m/%Y} "
                                  f"(más de {dias_constancia} días). Verificá que siga vigente.", [p.origen]))

    # ---- requisitos según el tipo de trámite
    req = _yaml("requisitos_expediente.yaml")
    if tramite and isinstance(req, dict):
        conf = (req.get("tramites") or {}).get(tramite)
        if not conf:
            raise ValueError(f"Trámite desconocido. Opciones: {', '.join(sorted((req.get('tramites') or {})))}")
        for r in conf.get("documentos", []):
            if not re.search(r["buscar"], todo, re.I):
                H.append(Hallazgo(r.get("gravedad", "media"), "Falta un documento",
                                  f"No encontré: {r['documento']}.", []))
    if isinstance(req, dict):
        for c in req.get("condicionales", []):
            if re.search(c["si"], todo, re.I) and not re.search(c["entonces"], todo, re.I):
                H.append(Hallazgo(c.get("gravedad", "media"), "Falta lo que corresponde", c["aviso"], []))

    # ---- citas que suelen estar mal (lista negra común)
    for c in validar._citas():
        m = re.search(c["buscar"], bajo, flags=re.I)
        if m:
            H.append(Hallazgo("baja", "Cita a revisar", c["aviso"], []))

    orden = {"alta": 0, "media": 1, "baja": 2}
    return sorted(H, key=lambda h: orden.get(h.gravedad, 3))


def tramites():
    req = _yaml("requisitos_expediente.yaml")
    return {k: v.get("nombre", k) for k, v in ((req or {}).get("tramites") or {}).items()}


def informe(hallazgos):
    if not hallazgos:
        return "Sin hallazgos. Igual: la lectura de quien firma manda."
    c = collections.Counter(h.gravedad for h in hallazgos)
    lineas = [f"{len(hallazgos)} hallazgos (alta {c['alta']}, media {c['media']}, baja {c['baja']}). "
              "Son indicios a verificar, no conclusiones."]
    for h in hallazgos:
        donde = f"  [{'; '.join(h.origenes[:3])}]" if h.origenes else ""
        lineas.append(f"[{h.gravedad}] {h.tipo}: {h.texto}{donde}")
    return "\n".join(lineas)


def guardar_csv(hallazgos, destino):
    with open(destino, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["gravedad", "tipo", "hallazgo", "dónde"])
        for h in hallazgos:
            w.writerow([textos.celda_csv(x) for x in h.fila()])
    return destino
