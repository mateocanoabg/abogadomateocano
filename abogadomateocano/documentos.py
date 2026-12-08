"""Comparar dos versiones de un documento y limpiarlo antes de enviarlo.

Comparar muestra qué cambió entre dos versiones del mismo documento.
contrato en el expediente con cláusulas distintas.
Limpiar borra autor, comentarios de propiedades y datos ocultos del archivo.
"""

import difflib
import html
import os

from . import extraer


def _parrafos(ruta):
    texto = "\n".join(p.texto for p in extraer.leer(ruta))
    return [" ".join(x.split()) for x in texto.split("\n") if x.strip()]


def comparar(ruta_a, ruta_b):
    """Devuelve la lista de cambios: (tipo, texto_a, texto_b)."""
    a, b = _parrafos(ruta_a), _parrafos(ruta_b)
    cambios = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        tipo = {"replace": "cambiado", "delete": "quitado", "insert": "agregado"}[op]
        cambios.append((tipo, "\n".join(a[i1:i2]), "\n".join(b[j1:j2])))
    return cambios


def _marcar(viejo, nuevo):
    """Marca palabra por palabra lo que cambió dentro de un párrafo."""
    va, vb = viejo.split(), nuevo.split()
    salida_a, salida_b = [], []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, va, vb).get_opcodes():
        pa, pb = html.escape(" ".join(va[i1:i2])), html.escape(" ".join(vb[j1:j2]))
        if op == "equal":
            salida_a.append(pa)
            salida_b.append(pb)
        else:
            if pa:
                salida_a.append(f"<del>{pa}</del>")
            if pb:
                salida_b.append(f"<ins>{pb}</ins>")
    return " ".join(salida_a), " ".join(salida_b)


def informe_html(ruta_a, ruta_b, cambios):
    filas = []
    for tipo, a, b in cambios:
        ma, mb = _marcar(a, b)
        filas.append(f"<tr><td class='t'>{tipo}</td><td>{ma}</td><td>{mb}</td></tr>")
    return (
        "<!DOCTYPE html><html lang='es'><meta charset='utf-8'><title>Comparación</title>"
        "<style>body{font-family:Arial;margin:20px}table{border-collapse:collapse;width:100%}"
        "td,th{border:1px solid #ccc;padding:8px;vertical-align:top}del{background:#fdd}"
        "ins{background:#dfd;text-decoration:none}.t{font-weight:bold}</style>"
        f"<h1>Comparación de versiones</h1><p>{len(cambios)} diferencias entre "
        f"<b>{html.escape(os.path.basename(ruta_a))}</b> y <b>{html.escape(os.path.basename(ruta_b))}</b>.</p>"
        "<table><tr><th>Qué</th><th>Versión 1</th><th>Versión 2</th></tr>" + "".join(filas) +
        "</table><p>abogadomateocano, creado por el Dr. Mateo Cano.</p></html>"
    )


def limpiar(ruta, destino, autor=""):
    """Copia el documento sin datos ocultos (autor, comentarios de propiedades, metadatos)."""
    ext = os.path.splitext(ruta)[1].lower()
    if ext == ".docx":
        import docx
        d = docx.Document(ruta)
        cp = d.core_properties
        for campo in ("author", "last_modified_by", "comments", "keywords", "subject",
                      "category", "content_status", "identifier", "version"):
            setattr(cp, campo, autor if campo in ("author", "last_modified_by") else "")
        cp.revision = 1
        # Comentarios al margen: se quitan las marcas del texto
        cuerpo = d.element.body
        for marca in cuerpo.xpath(".//w:commentRangeStart|.//w:commentRangeEnd|.//w:commentReference"):
            marca.getparent().remove(marca)
        d.save(destino)
        _quitar_partes_docx(destino)
    elif ext == ".pdf":
        from pypdf import PdfReader, PdfWriter
        w = PdfWriter()
        for pagina in PdfReader(ruta).pages:
            w.add_page(pagina)
        w.add_metadata({"/Author": autor, "/Creator": "", "/Producer": "", "/Title": ""})
        with open(destino, "wb") as f:
            w.write(f)
    else:
        raise ValueError("Solo Word (.docx) y PDF")
    return destino


def _quitar_partes_docx(ruta):
    """Saca del .docx los archivos internos de comentarios y propiedades personalizadas."""
    import shutil
    import tempfile
    import zipfile
    fuera = ("word/comments.xml", "word/commentsExtended.xml", "word/commentsIds.xml",
             "word/people.xml", "docProps/custom.xml")
    fd, tmp = tempfile.mkstemp(suffix=".docx")
    os.close(fd)
    with zipfile.ZipFile(ruta) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename in fuera:
                continue
            datos = zin.read(item.filename)
            if item.filename in ("[Content_Types].xml", "word/_rels/document.xml.rels", "_rels/.rels"):
                texto = datos.decode("utf-8")
                for f in fuera:
                    base = f.split("/")[-1]
                    texto = _quitar_referencia(texto, base)
                datos = texto.encode("utf-8")
            zout.writestr(item, datos)
    shutil.move(tmp, ruta)


def _quitar_referencia(xml, archivo):
    import re
    return re.sub(r"<(Override|Relationship)[^>]*" + re.escape(archivo) + r"[^>]*/>", "", xml)
