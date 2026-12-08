"""Opiniones y mejoras de los usuarios, siempre con su permiso.

Nada se envía solo. El programa:
1. Cuenta en tu PC cuántas veces usaste cada función (solo el nombre de la función y la cantidad,
   nunca el contenido). Queda en uso.json. Se apaga con la variable AMC_SIN_CONTADOR=1.
2. Cuando vos querés opinar o avisar un error, arma un pedido en GitHub ya completo con tu texto,
   el diagnóstico y esos contadores. Lo ves antes y lo enviás vos desde el navegador. Si no
   tenés cuenta de GitHub, te deja el texto listo para enviarlo por correo.

Así funciona también el proyecto ECC: no sube diagnósticos automáticamente y las opiniones
se envían como pedidos públicos en GitHub que la persona confirma.
"""

import json
import os
import urllib.parse

from . import CONTACTO

REPO = "https://github.com/mateocanoabg/abogadomateocano"
RUTA_USO = os.path.join(os.path.expanduser("~"), "abogadomateocano", "uso.json")


def contar(funcion, ruta=None):
    if os.environ.get("AMC_SIN_CONTADOR") == "1" or not funcion:
        return
    ruta = ruta or RUTA_USO
    try:
        datos = json.load(open(ruta, encoding="utf-8")) if os.path.exists(ruta) else {}
        datos[funcion] = int(datos.get(funcion, 0)) + 1
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=1)
    except (OSError, ValueError):
        pass  # contar nunca debe romper el programa


def uso(ruta=None):
    ruta = ruta or RUTA_USO
    try:
        return json.load(open(ruta, encoding="utf-8")) if os.path.exists(ruta) else {}
    except (OSError, ValueError):
        return {}


TIPOS = {"error": ("error", "Algo no funciona"), "idea": ("idea", "Idea o mejora"), "opinion": ("opinion", "Opinión")}


def armar(tipo, texto, con_diagnostico=True, ruta_uso=None):
    """Devuelve (enlace_github, texto_para_correo). No envía nada."""
    etiqueta, titulo = TIPOS.get(tipo, TIPOS["opinion"])
    partes = [texto.strip() or "(sin texto)"]
    usos = uso(ruta_uso)
    if usos:
        partes.append("Funciones que uso (cantidad de veces):\n" +
                      "\n".join(f"- {k}: {v}" for k, v in sorted(usos.items(), key=lambda x: -x[1])))
    if con_diagnostico:
        from . import diagnostico
        partes.append("Diagnóstico:\n```\n" + diagnostico.correr() + "\n```")
    cuerpo = "\n\n".join(partes)
    enlace = f"{REPO}/issues/new?" + urllib.parse.urlencode(
        {"title": f"{titulo}: {texto.strip()[:60]}", "body": cuerpo[:6000], "labels": etiqueta})
    correo = f"Para: {CONTACTO}\nAsunto: {titulo}\n\n{cuerpo}"
    return enlace, correo
