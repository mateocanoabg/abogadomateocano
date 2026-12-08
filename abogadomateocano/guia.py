"""Guía de juzgados y organismos de Catamarca: dirección, teléfono, correo y fuente oficial.

Datos de recetas/guia_judicial_catamarca.json (fuentes oficiales con fecha). Cambian seguido:
lo marcado "verificar" no está confirmado.
"""

import json
import os
import unicodedata

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
GUIA = os.path.join(RAIZ, "recetas", "guia_judicial_catamarca.json")


def _n(t):
    t = unicodedata.normalize("NFD", str(t or "").lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def cargar(ruta=None):
    with open(ruta or GUIA, encoding="utf-8") as f:
        return json.load(f)


def buscar(consulta, guia=None, maximo=8):
    guia = guia or cargar()
    palabras = [p for p in _n(consulta).split() if len(p) > 1]
    res = []
    for o in guia["organismos"]:
        campo = _n(" ".join([o.get("nombre", ""), o.get("fuero", ""), o.get("tipo", ""), " ".join(o.get("alias", []))]))
        puntos = sum(1 for p in palabras if p in campo)
        if puntos and puntos >= max(1, len(palabras) - 1):
            res.append((puntos, o))
    res.sort(key=lambda x: -x[0])
    return [o for _, o in res[:maximo]]


def ficha(o):
    partes = [o["nombre"]]
    for etiqueta, clave in (("Dirección", "direccion"), ("Teléfono", "telefono"), ("Correo", "email"), ("Horario", "horario"), ("Nota", "nota")):
        if o.get(clave):
            partes.append(f"  {etiqueta}: {o[clave]}")
    estado = "confirmado" if o.get("verificado") else "verificar"
    partes.append(f"  Fuente: {o.get('fuente', '')} ({estado})")
    return "\n".join(partes)


def informe(consulta, guia=None):
    guia = guia or cargar()
    res = buscar(consulta, guia)
    if not res:
        return f"No encontré '{consulta}' en la guía. Probá con otra palabra (juzgado, civil, laboral, registro, catastro, fiscalía)."
    cab = f"Guía actualizada al {guia['meta']['actualizado']}. {guia['meta']['aviso']}"
    return cab + "\n\n" + "\n\n".join(ficha(o) for o in res)
