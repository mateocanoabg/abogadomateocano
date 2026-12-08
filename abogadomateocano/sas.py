"""Guía para constituir una SAS (Ley 27.349): reglas de la ley, notas por jurisdicción y lista de datos a juntar.

Lee la tabla editable recetas/guia_sas.yaml. Cada fila dice si está verificada con el texto oficial.
No arma el estatuto ni presenta nada: ordena lo que hay que saber y juntar antes de ir al registro.
"""

import os

import yaml

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TABLA = os.path.join(RAIZ, "recetas", "guia_sas.yaml")


def cargar(ruta=None):
    with open(ruta or TABLA, encoding="utf-8") as f:
        return yaml.safe_load(f)


def _marca(fila):
    return "" if fila.get("estado") == "verificado" else " [VERIFICAR]"


def informe(jurisdiccion=None, checklist=False, datos=None):
    d = datos or cargar()
    j = (jurisdiccion or "").strip().lower()
    if j and j not in d["jurisdicciones"]:
        return f"No tengo notas para '{jurisdiccion}'. Hay: {', '.join(d['jurisdicciones'])}."
    out = [f"SAS: guía al {d['actualizado']}. Lo marcado [VERIFICAR] no está leído en el texto oficial."]
    if checklist:
        out.append("\nDatos a juntar antes de redactar:")
        out += [f"- {x}" for x in d["checklist"]]
        out.append("\nDespués de inscribirla:")
        out += [f"- {x}" for x in d["despues"]]
    else:
        out.append("\nLey 27.349:")
        out += [f"- {f['tema']}: {f['regla']} ({f['norma']}){_marca(f)}" for f in d["ley"]]
    for clave, jur in d["jurisdicciones"].items():
        if j and clave != j:
            continue
        out.append(f"\n{jur['nombre']}:")
        out += [f"- {r['regla']} ({r['norma']}){_marca(r)}" for r in jur["reglas"]]
    if not j:
        out.append("\nCada provincia tiene su registro y sus reglas. Usá --jurisdiccion para ver una sola.")
    out.append("Esto no es asesoramiento: confirmá con el registro y con el texto oficial antes de presentar.")
    return "\n".join(out)
