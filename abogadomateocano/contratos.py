"""Control de contratos: lo que no puede faltar y lo que no debería estar.

Las listas están en recetas/contratos.yaml. Cada organismo puede sumar sus
tipos de contrato o endurecer los controles sin tocar el código.
"""

import os
import re
import unicodedata

import yaml

RUTA = os.path.join(os.path.dirname(__file__), "..", "recetas", "contratos.yaml")


def _sin_tildes(texto):
    texto = unicodedata.normalize("NFD", texto or "")
    return "".join(c for c in texto if unicodedata.category(c) != "Mn").lower()


def cargar(ruta=None):
    for c in (ruta, os.path.join(os.getcwd(), "recetas", "contratos.yaml"), RUTA):
        if c and os.path.exists(c):
            with open(c, encoding="utf-8") as f:
                datos = yaml.safe_load(f) or {}
            # Los tipos entre privados (RR.HH., pymes, comercio exterior) se muestran junto a los demás.
            datos["tipos"] = {**datos.get("tipos", {}), **datos.get("tipos_privados", {})}
            return datos
    raise FileNotFoundError("No encuentro recetas/contratos.yaml")


def _aparece(texto, claves):
    return any(re.search(_sin_tildes(c), texto) for c in claves)


def revisar_contrato(texto, tipo="general", ruta=None):
    """Devuelve {'faltan': [...], 'presentes': [...], 'alertas_rojas': [...], 'documentos': [...]}"""
    conf = cargar(ruta)
    tipos = conf.get("tipos", {})
    if tipo not in tipos:
        raise KeyError(f"Tipo '{tipo}' no está. Disponibles: {', '.join(tipos)}")
    base = _sin_tildes(texto)

    comunes = conf.get("comunes_privado" if tipos[tipo].get("base") == "privado" else "comunes", {})
    clausulas = list(comunes.get("clausulas", []))
    clausulas += tipos[tipo].get("clausulas", [])
    rojas = list(comunes.get("alertas_rojas", []))
    rojas += tipos[tipo].get("alertas_rojas", [])

    faltan, presentes = [], []
    for c in clausulas:
        (presentes if _aparece(base, c["buscar"]) else faltan).append(c["nombre"])
    alertas = [r["nombre"] for r in rojas if _aparece(base, r["buscar"])]
    documentos = list(comunes.get("documentos", []))
    documentos += tipos[tipo].get("documentos", [])
    return {"tipo": tipos[tipo].get("nombre", tipo), "faltan": faltan, "presentes": presentes,
            "alertas_rojas": alertas, "documentos": documentos}


def informe(resultado):
    lineas = [f"CONTROL DE CONTRATO: {resultado['tipo']}", ""]
    lineas.append(f"Cláusulas que FALTAN ({len(resultado['faltan'])}):")
    lineas += [f"  ! {x}" for x in resultado["faltan"]] or ["  Ninguna."]
    lineas.append("")
    lineas.append(f"Cláusulas que PREOCUPAN ({len(resultado['alertas_rojas'])}):")
    lineas += [f"  ! {x}" for x in resultado["alertas_rojas"]] or ["  Ninguna."]
    lineas.append("")
    lineas.append(f"Cláusulas presentes ({len(resultado['presentes'])}):")
    lineas += [f"  ok {x}" for x in resultado["presentes"]]
    lineas.append("")
    lineas.append("Documentos que hay que pedir y que deben estar en el expediente:")
    lineas += [f"  [ ] {x}" for x in resultado["documentos"]]
    lineas += ["", "La búsqueda es por palabras: revisá a mano lo marcado antes de firmar."]
    return "\n".join(lineas)
