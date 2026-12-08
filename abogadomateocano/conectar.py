"""Conectar abogadomateocano con la IA que ya usás (Claude, Cursor y otras que aceptan MCP).

Muestra la configuración lista para pegar o, con --escribir, la suma al archivo de la IA
(antes guarda una copia .bak y no toca nada más). No envía nada a internet.
"""
import json
import os
import shutil
import sys

NOMBRE = "abogadomateocano"


def raiz():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def servidor():
    return {"command": sys.executable or "python", "args": ["-m", "abogadomateocano", "mcp"], "cwd": raiz()}


def rutas():
    """Dónde guarda su configuración cada IA de escritorio (según el sistema)."""
    casa = os.path.expanduser("~")
    if sys.platform.startswith("win"):
        claude = os.path.join(os.environ.get("APPDATA") or os.path.join(casa, "AppData", "Roaming"), "Claude", "claude_desktop_config.json")
    elif sys.platform == "darwin":
        claude = os.path.join(casa, "Library", "Application Support", "Claude", "claude_desktop_config.json")
    else:
        claude = os.path.join(casa, ".config", "Claude", "claude_desktop_config.json")
    return {"claude": claude, "cursor": os.path.join(casa, ".cursor", "mcp.json")}


def sumar(destino):
    """Agrega el servidor a la configuración (la crea si no existe) y devuelve la ruta de la copia."""
    datos = {}
    copia = ""
    if os.path.isfile(destino):
        with open(destino, encoding="utf-8") as f:
            crudo = f.read()
        try:
            datos = json.loads(crudo) if crudo.strip() else {}
        except ValueError:
            raise ValueError("El archivo de configuración no es un JSON válido; no lo toqué: " + destino)
        copia = destino + ".bak"
        shutil.copy2(destino, copia)
    if not isinstance(datos, dict):
        raise ValueError("El archivo de configuración tiene otro formato; no lo toqué: " + destino)
    datos.setdefault("mcpServers", {})[NOMBRE] = servidor()
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
    return copia


def texto():
    cfg = json.dumps({"mcpServers": {NOMBRE: servidor()}}, ensure_ascii=False, indent=2)
    r = rutas()
    return "\n".join([
        "Conectar tu IA con abogadomateocano (necesita: pip install mcp)",
        "",
        "1. Claude de escritorio, Cursor y otras con MCP: pegá esto en su configuración,",
        "   o corré  python -m abogadomateocano conectar --escribir claude  (o cursor).",
        "",
        cfg,
        "",
        "   Archivo de Claude de escritorio: " + r["claude"],
        "   Archivo de Cursor: " + r["cursor"],
        "",
        "2. Claude Code:  claude mcp add " + NOMBRE + " -- " + (sys.executable or "python") + " -m abogadomateocano mcp",
        "",
        "3. ChatGPT, Grok y las apps del celular: piden un servidor MCP en internet (con dirección https).",
        "   Este programa no lo ofrece a propósito: trabaja con archivos de tu PC y no se expone.",
        "   Con esas IA usá el chat de este programa (python -m abogadomateocano panel) o el bot de Telegram.",
        "",
        "Después de conectar, reiniciá la IA y pedile, por ejemplo: \"calculá este plazo\" o \"controlá este Word\".",
        "La IA solo ve las carpetas permitidas (AMC_MCP_CARPETAS). Para expedientes con datos, usá una IA local.",
    ])


def correr(escribir=""):
    if not escribir:
        return texto()
    r = rutas()
    if escribir not in r:
        raise ValueError("Elegí claude o cursor")
    copia = sumar(r[escribir])
    salida = "Listo: sumé " + NOMBRE + " en " + r[escribir] + ". Reiniciá la IA."
    if copia:
        salida += "\nGuardé la copia anterior en " + copia
    return salida
