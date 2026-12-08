"""Enseñarle al programa un documento nuevo, sin programar.

1. plantilla_desde_documento: tomás un Word que ya hiciste (por ejemplo una
   resolución vieja), le decís qué textos cambian cada vez y los reemplaza por
   campos {{ asi }}. Queda una plantilla lista.
2. receta_desde_plantilla: lee los campos de una plantilla y escribe el
   esqueleto de la receta .yaml para que completes dónde buscar cada dato.
"""

import re

import yaml


def _reemplazar_en_parrafo(parrafo, buscar, poner):
    if buscar not in parrafo.text:
        return 0
    # Primero se intenta dentro de cada tramo para conservar el formato
    total = 0
    for run in parrafo.runs:
        if buscar in run.text:
            total += run.text.count(buscar)
            run.text = run.text.replace(buscar, poner)
    if total == 0 and parrafo.runs:
        # El texto estaba partido en varios tramos: se une en el primero
        texto = parrafo.text
        total = texto.count(buscar)
        parrafo.runs[0].text = texto.replace(buscar, poner)
        for run in parrafo.runs[1:]:
            run.text = ""
    return total


def _parrafos(doc):
    for p in doc.paragraphs:
        yield p
    for tabla in doc.tables:
        for fila in tabla.rows:
            for celda in fila.cells:
                yield from celda.paragraphs
    for seccion in doc.sections:
        for parte in (seccion.header, seccion.footer):
            yield from parte.paragraphs


def plantilla_desde_documento(origen, destino, reemplazos):
    """reemplazos: {"texto que cambia": "nombre_del_campo"}. Devuelve cuántos cambió por campo."""
    import docx
    doc = docx.Document(origen)
    conteo = {}
    # Primero los textos más largos, para no romper uno que contiene a otro
    for buscar in sorted(reemplazos, key=len, reverse=True):
        campo = reemplazos[buscar]
        if not re.fullmatch(r"[a-z_][a-z0-9_]*", campo):
            raise ValueError(f"Nombre de campo inválido: {campo} (usar minúsculas y guion bajo)")
        n = sum(_reemplazar_en_parrafo(p, buscar, "{{ " + campo + " }}") for p in _parrafos(doc))
        conteo[campo] = conteo.get(campo, 0) + n
    cp = doc.core_properties
    cp.author = ""
    cp.last_modified_by = ""
    cp.comments = ""
    doc.save(destino)
    return conteo


def campos_de_plantilla(ruta):
    import docx
    doc = docx.Document(ruta)
    texto = "\n".join(p.text for p in _parrafos(doc))
    campos = re.findall(r"\{\{\s*([a-zA-Z_][\w]*)", texto)
    listas = re.findall(r"\{%-?p?\s*for\s+\w+\s+in\s+(\w+)", texto)
    vistos = []
    for c in campos:
        if c not in vistos and c not in ("loop",):
            vistos.append(c)
    return vistos, sorted(set(listas))


ADIVINAR = {
    "expediente": {"buscar": "expediente_gde", "control": "expediente"},
    "cuit": {"buscar": "cuit", "control": "cuit"},
    "dni": {"buscar": "dni", "control": "dni"},
    "monto": {"buscar": "monto", "control": "monto"},
    "email": {"buscar": "email"},
    "fecha": {"calcular": "hoy_largo"},
}


def receta_desde_plantilla(plantilla, destino, nombre="Receta nueva"):
    campos, listas = campos_de_plantilla(plantilla)
    conf = {}
    for c in campos:
        entrada = {"pregunta": c.replace("_", " ").capitalize()}
        for clave, extra in ADIVINAR.items():
            if clave in c:
                entrada.update(extra)
                break
        if c.endswith("_letras"):
            base = c[: -len("_letras")]
            entrada = {"calcular": f"en_letras:{base}"}
        conf[c] = entrada
    receta = {
        "nombre": nombre,
        "descripcion": "Completá dónde se busca cada dato. Ver docs/COMO_ENSENARLE.md",
        "documentos": [{"plantilla": plantilla.replace("\\", "/"), "salida": nombre + ".docx"}],
        "campos": conf,
    }
    if listas:
        receta["listas"] = {l: {"buscar_regex": "(?im)^a orden (?P<orden>\\d+),?\\s*(?P<texto>.+)$"} for l in listas}
    with open(destino, "w", encoding="utf-8") as f:
        yaml.safe_dump(receta, f, allow_unicode=True, sort_keys=False)
    return receta
