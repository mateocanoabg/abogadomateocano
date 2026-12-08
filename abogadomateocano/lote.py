"""Armar muchos documentos de una vez desde una planilla (Excel o CSV).

Cada fila de la planilla es un documento: notas, contratos, adendas,
resoluciones. La primera fila lleva el nombre de cada dato de la receta
(por ejemplo: destinatario, referencia, motivo). Para no adivinar los nombres,
el programa arma la planilla vacía de cada receta.
"""

import csv
import os

from .armar import armar
from .recetas import Receta
from .textos import celda_csv


def campos_a_cargar(ruta_receta):
    r = Receta(ruta_receta)
    return {k: (v or {}).get("pregunta", k) for k, v in r.campos.items()
            if not (v or {}).get("calcular")}


def planilla_vacia(ruta_receta, destino):
    """Crea la planilla con una columna por dato. .xlsx si hay openpyxl; si no, .csv."""
    campos = campos_a_cargar(ruta_receta)
    if destino.lower().endswith(".xlsx"):
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font
            wb = Workbook()
            ws = wb.active
            ws.title = "Datos"
            ws.append(list(campos.keys()))
            ws.append(list(campos.values()))
            for c in ws[1]:
                c.font = Font(bold=True)
            for c in ws[2]:
                c.font = Font(italic=True, color="888888")
            wb.properties.creator = "Dr. Mateo Cano"
            wb.save(destino)
            return destino
        except ImportError:
            destino = destino[:-5] + ".csv"
    with open(destino, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(list(campos.keys()))
        w.writerow([celda_csv(x) for x in campos.values()])
    return destino


def leer_planilla(ruta):
    """Devuelve la lista de filas como diccionarios. Saltea la fila de ayuda y las vacías."""
    if ruta.lower().endswith(".xlsx"):
        from openpyxl import load_workbook
        ws = load_workbook(ruta, data_only=True).active
        filas = [[("" if c is None else str(c).strip()) for c in fila] for fila in ws.iter_rows(values_only=True)]
    else:
        with open(ruta, encoding="utf-8-sig") as f:
            muestra = f.read(2048)
            f.seek(0)
            sep = ";" if muestra.count(";") >= muestra.count(",") else ","
            filas = [[c.strip() for c in fila] for fila in csv.reader(f, delimiter=sep)]
    if not filas:
        return []
    cabecera = [c.strip() for c in filas[0]]
    salida = []
    for fila in filas[1:]:
        datos = {cabecera[i]: v for i, v in enumerate(fila) if i < len(cabecera) and cabecera[i] and v}
        if not datos:
            continue
        salida.append(datos)
    return salida


def es_fila_de_ayuda(datos, ruta_receta):
    preguntas = set(campos_a_cargar(ruta_receta).values())
    return datos and all(v in preguntas for v in datos.values())


def armar_lote(ruta_receta, ruta_planilla, carpeta_salida="salida_lote", autor=""):
    """Arma un juego de documentos por fila. Devuelve la lista de resultados y el resumen .csv."""
    os.makedirs(carpeta_salida, exist_ok=True)
    resultados = []
    for n, datos in enumerate(leer_planilla(ruta_planilla), 1):
        if es_fila_de_ayuda(datos, ruta_receta):
            continue
        carpeta = os.path.join(carpeta_salida, f"fila_{n:03d}")
        try:
            res = armar(ruta_receta, [], datos, carpeta, preguntar=None, autor=autor, usar_ocr=False)
            resultados.append({"fila": n, "carpeta": carpeta, "documentos": [os.path.basename(g) for g in res["generados"]],
                               "alertas": res["alertas"]})
        except Exception as e:
            resultados.append({"fila": n, "carpeta": carpeta, "documentos": [], "alertas": [f"ERROR: {e}"]})
    resumen = os.path.join(carpeta_salida, "RESUMEN_LOTE.csv")
    with open(resumen, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["fila", "documentos", "cantidad de alertas", "alertas"])
        for r in resultados:
            w.writerow([celda_csv(x) for x in (r["fila"], " | ".join(r["documentos"]), len(r["alertas"]),
                                                " | ".join(r["alertas"])[:2000])])
    return resultados, resumen
