"""Busca datos personales reales antes de publicar. Lo corre el control automático.

Avisa si encuentra un CUIT válido o un expediente que no sean de los ejemplos
ficticios permitidos, o archivos que no deberían estar.
"""

import os
import re
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, RAIZ)

from abogadomateocano import validar  # noqa: E402

PERMITIDOS_CUIT = {"30712345671", "20123456786", "20000000000", "27999999994"}
EXPEDIENTE_FICTICIO = re.compile(r"-(EJEMPLO|XXX|ABCD|PRUEBA)\b")
SALTEAR = {".git", ".venv", "venv", "__pycache__", "node_modules"}
PROHIBIDOS = (".db", ".env", ".pem", ".key")


def textos():
    for base, dirs, archivos in os.walk(RAIZ):
        dirs[:] = [d for d in dirs if d not in SALTEAR]
        for a in archivos:
            ruta = os.path.join(base, a)
            if a.endswith(PROHIBIDOS):
                yield ruta, None
                continue
            if a.endswith(".docx"):
                import docx
                d = docx.Document(ruta)
                yield ruta, "\n".join(p.text for p in d.paragraphs)
            elif a.endswith((".py", ".md", ".yaml", ".yml", ".txt", ".cff", ".toml", ".json")):
                with open(ruta, encoding="utf-8", errors="ignore") as f:
                    yield ruta, f.read()


def main():
    problemas = []
    for ruta, texto in textos():
        rel = os.path.relpath(ruta, RAIZ)
        if texto is None:
            problemas.append(f"{rel}: este tipo de archivo no se publica")
            continue
        for m in re.finditer(r"\b(?:20|23|24|27|30|33|34)-?\d{8}-?\d\b", texto):
            digitos = re.sub(r"\D", "", m.group(0))
            if validar.cuit_valido(digitos) and digitos not in PERMITIDOS_CUIT:
                problemas.append(f"{rel}: CUIT que parece real ({m.group(0)})")
        for m in re.finditer(r"\bEX-\d{4}-\d{6,8}-\s*-?\s*[A-Z]{2,6}-[A-Z0-9#]+", texto):
            if not EXPEDIENTE_FICTICIO.search(m.group(0)):
                problemas.append(f"{rel}: expediente que parece real ({m.group(0)})")
    if problemas:
        print("Se encontraron posibles datos reales:")
        for p in problemas:
            print("  !", p)
        return 1
    print("Sin datos reales a la vista.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
