"""Armar los documentos de una receta y dejar el informe de control."""

import datetime as _dt
import json
import os
import re

from . import FIRMA, extraer, validar
from .recetas import Receta


def _nombre_archivo(patron, valores):
    try:
        nombre = patron.format(**{k: v for k, v in valores.items() if isinstance(v, str)})
    except (KeyError, IndexError):
        nombre = patron
    return re.sub(r'[\\/:*?"|<>]+', "-", nombre).strip()


def _limpiar_metadatos(ruta, autor):
    import docx
    d = docx.Document(ruta)
    cp = d.core_properties
    cp.author = autor or ""
    cp.last_modified_by = autor or ""
    cp.comments = ""
    cp.title = cp.title or ""
    d.save(ruta)


def _texto_docx(ruta):
    return "\n".join(p.texto for p in extraer.leer(ruta, usar_ocr=False))


def armar(ruta_receta, archivos=(), datos_manual=None, carpeta_salida="salida",
          preguntar=None, autor="", usar_ocr=True):
    """Arma todos los documentos de la receta. Devuelve un dict con el resultado."""
    from docxtpl import DocxTemplate

    receta = Receta(ruta_receta)
    paginas = extraer.leer_varios(list(archivos), usar_ocr=usar_ocr)
    valores, origen, alertas = receta.resolver(paginas, datos_manual, preguntar)
    os.makedirs(carpeta_salida, exist_ok=True)

    generados = []
    for doc in receta.documentos:
        plantilla = DocxTemplate(receta.ruta_plantilla(doc["plantilla"]))
        plantilla.render(valores)
        nombre = _nombre_archivo(doc.get("salida", os.path.basename(doc["plantilla"])), valores)
        if not nombre.lower().endswith(".docx"):
            nombre += ".docx"
        ruta = os.path.join(carpeta_salida, nombre)
        plantilla.save(ruta)
        _limpiar_metadatos(ruta, autor)
        for a in validar.revisar_texto(_texto_docx(ruta)):
            alertas.append(f"{nombre}: {a}")
        generados.append(ruta)

    informe = _informe(receta, valores, origen, alertas, archivos, generados)
    ruta_informe = os.path.join(carpeta_salida, "CONTROL.txt")
    with open(ruta_informe, "w", encoding="utf-8") as f:
        f.write(informe)
    with open(os.path.join(carpeta_salida, "datos_usados.json"), "w", encoding="utf-8") as f:
        json.dump({"valores": valores, "origen": origen}, f, ensure_ascii=False, indent=2, default=str)
    return {"generados": generados, "alertas": alertas, "informe": ruta_informe,
            "valores": valores, "origen": origen}


def _informe(receta, valores, origen, alertas, archivos, generados):
    lineas = [
        f"INFORME DE CONTROL: {receta.nombre}",
        f"Fecha: {_dt.datetime.now():%d/%m/%Y %H:%M}",
        "",
        "Archivos leídos:",
        *[f"  - {os.path.basename(a)}" for a in archivos],
        "",
        "Documentos armados:",
        *[f"  - {os.path.basename(g)}" for g in generados],
        "",
        "Cada dato y de dónde salió (revisalo antes de firmar):",
    ]
    for nombre, valor in valores.items():
        if isinstance(valor, list):
            lineas.append(f"  {nombre}: {len(valor)} elementos ({origen.get(nombre, '')})")
            for item in valor[:30]:
                lineas.append(f"      - {item}")
        else:
            lineas.append(f"  {nombre}: {valor}  [{origen.get(nombre, '')}]")
    lineas += ["", f"Alertas ({len(alertas)}):"]
    lineas += [f"  ! {a}" for a in alertas] or ["  Sin alertas."]
    lineas += ["", "Este control ayuda pero no reemplaza la lectura de quien firma.", FIRMA]
    return "\n".join(lineas)
