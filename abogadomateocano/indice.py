"""Índice del expediente: qué hay en cada página.

Para cada página dice qué tipo de documento parece (resolución, dictamen, nota,
factura, contrato, adenda...), qué números de documento, fechas, montos y CUIT
aparecen, y el primer renglón. Sale como .csv que abre Excel.
"""

import csv
import os
import re

from . import extraer, patrones

TIPOS = [
    ("Adenda", r"\badenda\b|\baddenda\b"),
    ("Contrato", r"\bcontrato\b"),
    ("Convenio", r"\bconvenio\b"),
    ("Resolución", r"\bresoluci[oó]n\b|\bres(?:u[eé]lve|uelvo)\b"),
    ("Disposición", r"\bdisposici[oó]n\b|\bdisp[oó]nese\b"),
    ("Decreto", r"\bdecreto\b|\bdecreta\b"),
    ("Dictamen", r"\bdictamen\b"),
    ("Providencia o pase", r"\bprovidencia\b|\bpase\b|\bgir[eé]se\b|\bremito\b"),
    ("Informe", r"\binforme\b"),
    ("Nota", r"\bnota\b|\bme dirijo\b"),
    ("Factura o recibo", r"\bfactura\b|\brecibo\b|\bc\.?a\.?e\.?\b"),
    ("Presupuesto", r"\bpresupuesto\b|\bcotizaci[oó]n\b"),
    ("Orden de pago", r"\borden de pago\b"),
    ("Acta", r"\bacta\b"),
    ("Constancia o certificado", r"\bconstancia\b|\bcertificad[oa]\b"),
    ("Notificación", r"\bnotificaci[oó]n\b|\bc[eé]dula\b|\bnotif[ií]quese\b"),
    ("Póliza o seguro", r"\bp[oó]liza\b|\baseguradora\b"),
]


def tipo_pagina(texto):
    cabeza = texto[:600].lower()
    for nombre, patron in TIPOS:
        if re.search(patron, cabeza):
            return nombre
    return ""


def filas(rutas, usar_ocr=True):
    salida = []
    for pg in extraer.leer_varios(rutas, usar_ocr=usar_ocr):
        t = pg.texto
        renglon = next((r.strip() for r in t.splitlines() if len(r.strip()) > 3), "")
        salida.append({
            "archivo": os.path.basename(pg.archivo), "pagina": pg.numero,
            "tipo": tipo_pagina(t) or ("(sin texto)" if not t.strip() else ""),
            "documentos": ", ".join(patrones.buscar("numero_gde_corto", t, todos=True)[:4]),
            "fechas": ", ".join((patrones.buscar("fecha", t, todos=True) + patrones.buscar("fecha_larga", t, todos=True))[:4]),
            "montos": ", ".join(patrones.buscar("monto", t, todos=True)[:4]),
            "cuit": ", ".join(patrones.buscar("cuit", t, todos=True)[:3]),
            "primer_renglon": renglon[:120], "ocr": "sí" if pg.ocr else "",
        })
    return salida


def guardar_csv(lista, destino):
    with open(destino, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(lista[0].keys()) if lista else ["archivo"], delimiter=";")
        w.writeheader()
        from .textos import celda_csv
        w.writerows({k: celda_csv(v) for k, v in fila.items()} for fila in lista)
    return destino


def resumen(lista):
    cuenta = {}
    for f in lista:
        cuenta[f["tipo"] or "otro"] = cuenta.get(f["tipo"] or "otro", 0) + 1
    partes = [f"{k}: {v}" for k, v in sorted(cuenta.items(), key=lambda x: -x[1])]
    return f"{len(lista)} páginas. " + "; ".join(partes)
