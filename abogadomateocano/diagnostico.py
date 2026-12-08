"""Diagnóstico para pedir ayuda sin mostrar datos de nadie.

Hace pruebas chicas con datos inventados y arma un informe corto: versión, sistema,
librerías, recetas y plantillas, y si cada función anda. No lee tus documentos, no
incluye nombres de usuario ni rutas de tu PC, y no envía nada: el informe queda en un
archivo y lo pegás vos donde quieras (por ejemplo en un Issue de GitHub).
"""

import datetime as dt
import importlib
import importlib.util
import os
import platform
import re
import sys

from . import FIRMA

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LIBRERIAS = ["docx", "docxtpl", "pypdf", "pdfplumber", "yaml", "num2words", "openpyxl", "reportlab", "holidays", "mcp", "docx2pdf"]
OPCIONALES = {"mcp", "holidays", "pdfplumber", "docx2pdf"}


def limpiar(texto):
    """Saca rutas de la PC y nombres de usuario de cualquier texto."""
    texto = str(texto)
    for valor in {RAIZ, os.getcwd(), os.path.expanduser("~"), os.environ.get("USERNAME", ""),
                  os.environ.get("USER", "")}:
        if valor and len(valor) > 2:
            texto = texto.replace(valor, "<carpeta>")
    texto = re.sub(r"[A-Za-z]:\\[^\s'\"]+", "<ruta>", texto)
    texto = re.sub(r"/(?:home|Users)/[^\s'\"]+", "<ruta>", texto)
    return texto[:300]


def _probar(nombre, funcion):
    try:
        detalle = funcion()
        return (nombre, True, detalle or "")
    except Exception as e:  # el diagnóstico nunca debe romperse
        return (nombre, False, f"{type(e).__name__}: {limpiar(e)}")


def _p_plazos():
    from . import plazos
    cal = plazos.Calendario()
    venc, _ = cal.sumar(dt.date(2026, 3, 2), 5)
    return f"5 días hábiles desde 02/03/2026 vencen el {venc:%d/%m/%Y}"


def _p_tapar():
    from . import anonimizar
    t, n = anonimizar.tapar_texto("DNI 12.345.678, correo prueba@ejemplo.com")
    if "12.345.678" in t or "prueba@ejemplo.com" in t:
        raise RuntimeError("no tapó los datos de prueba")
    return f"tapó {len(n)} datos de prueba"


def _p_claro():
    from . import claridad
    claridad.revisar("A los fines de la presente, se solicita atento a lo expuesto.")
    return "ok"


def _p_buscar():
    from . import preguntar
    from .extraer import Pagina
    idx = preguntar.Indice([Pagina("prueba.pdf", 1, "El plazo vence el lunes en la oficina central.")])
    res = idx.buscar("plazo", 1)
    if not res:
        raise RuntimeError("la búsqueda de prueba no encontró nada")
    return "encontró la página de prueba"


def _p_recetas():
    from .recetas import NO_RECETAS, Receta
    buenas, malas = 0, []
    for carpeta in ("recetas", "recetas_comunidad", "mis_recetas"):
        base = os.path.join(RAIZ, carpeta)
        for raiz, _, archivos in os.walk(base):
            for a in archivos:
                if a.endswith(".yaml") and a not in NO_RECETAS:
                    try:
                        Receta(os.path.join(raiz, a))
                        buenas += 1
                    except Exception as e:
                        malas.append(f"{a}: {type(e).__name__}")
    if malas:
        raise RuntimeError(f"{buenas} bien, con problemas: {', '.join(malas)}")
    return f"{buenas} recetas se cargan bien"


def _p_plantillas():
    carpeta = os.path.join(RAIZ, "plantillas")
    n = len([a for a in os.listdir(carpeta) if a.endswith(".docx")]) if os.path.isdir(carpeta) else 0
    if n == 0:
        raise RuntimeError("no hay plantillas .docx")
    return f"{n} plantillas"


def correr():
    lineas = [FIRMA, f"Fecha: {dt.date.today():%d/%m/%Y}",
              f"Python {platform.python_version()} en {platform.system()} {platform.release()}", "", "LIBRERÍAS"]
    for nombre in LIBRERIAS:
        hay = importlib.util.find_spec(nombre) is not None
        marca = "ok" if hay else ("falta (opcional)" if nombre in OPCIONALES else "FALTA")
        lineas.append(f"  {nombre}: {marca}")
    lineas += ["", "PRUEBAS CON DATOS INVENTADOS"]
    fallas = 0
    for nombre, funcion in (("plazos", _p_plazos), ("tapar datos", _p_tapar), ("lenguaje claro", _p_claro),
                            ("buscar en el expediente", _p_buscar), ("recetas", _p_recetas),
                            ("plantillas", _p_plantillas)):
        _, ok, detalle = _probar(nombre, funcion)
        fallas += 0 if ok else 1
        lineas.append(f"  {'ok  ' if ok else 'FALLA'} {nombre}: {detalle}")
    lineas += ["", f"Resultado: {'todo bien' if fallas == 0 else str(fallas) + ' prueba(s) con problema'}",
               "Este informe no incluye documentos ni datos personales. Podés pegarlo en un Issue de GitHub o enviarlo a "
               "abogadomateocano@gmail.com."]
    return "\n".join(lineas)


def guardar(texto, carpeta=None):
    carpeta = carpeta or os.getcwd()
    ruta = os.path.join(carpeta, "diagnostico.txt")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(texto + "\n")
    return ruta


if __name__ == "__main__":  # pragma: no cover
    print(correr())
    sys.exit(0)
