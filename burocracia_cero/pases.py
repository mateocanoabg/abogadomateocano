"""Textos de pase listos para copiar y pegar.

Los textos están en recetas/pases.yaml y cada oficina puede sumar los suyos.
"""

import os
import re

import yaml

RUTA = os.path.join(os.path.dirname(__file__), "..", "recetas", "pases.yaml")


def cargar(ruta=None):
    with open(ruta or RUTA, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def armar_pase(clave, datos=None, ruta=None):
    catalogo = cargar(ruta)
    if clave not in catalogo:
        raise KeyError(f"No existe el pase '{clave}'. Disponibles: {', '.join(catalogo)}")
    texto = catalogo[clave]["texto"]
    datos = datos or {}

    def _poner(m):
        return str(datos.get(m.group(1), f"[COMPLETAR: {m.group(1)}]"))

    return re.sub(r"\{(\w+)\}", _poner, texto).strip()
