"""IA opcional, la que elija cada usuario.

Se configura en un archivo .env (ver .env.ejemplo). Sin configurar, el
programa funciona igual, sin IA. Proveedores:

  ninguno      sin IA (por defecto)
  local        Ollama o LM Studio en tu PC: nada sale de la computadora
  openai       OpenAI o cualquier servicio compatible (BC_IA_URL)
  openrouter   muchos modelos con una sola clave, varios gratis
  anthropic    Claude
  gemini       Google Gemini

Si la IA es de afuera de tu PC, antes de enviar se tapan CUIT, DNI, CBU,
correos y números de expediente (BC_IA_ANONIMIZAR=si, por defecto).
"""

import json
import os
import re
import urllib.error
import urllib.request

from . import patrones

DEFAULTS = {
    "local": {"url": "http://localhost:11434/v1/chat/completions", "modelo": "llama3.2"},
    "openai": {"url": "https://api.openai.com/v1/chat/completions", "modelo": "gpt-4o-mini"},
    "openrouter": {"url": "https://openrouter.ai/api/v1/chat/completions",
                   "modelo": "meta-llama/llama-3.3-70b-instruct:free"},
    "anthropic": {"url": "https://api.anthropic.com/v1/messages", "modelo": "claude-haiku-4-5"},
    "gemini": {"url": "https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
               "modelo": "gemini-2.0-flash"},
}

SISTEMA = ("Sos asistente de una oficina pública argentina. Respondés en castellano, breve y "
           "solo con lo que surge del texto. Si un dato no está, decís 'NO CONSTA'. No inventás.")


def cargar_env(ruta=".env"):
    """Lee un .env simple (CLAVE=valor) sin pisar variables ya definidas."""
    candidatos = [ruta, os.path.join(os.path.expanduser("~"), "BurocraciaCero", ".env")]
    for c in candidatos:
        if c and os.path.exists(c):
            with open(c, encoding="utf-8") as f:
                for linea in f:
                    linea = linea.strip()
                    if not linea or linea.startswith("#") or "=" not in linea:
                        continue
                    k, v = linea.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
            return c
    return None


def config():
    cargar_env()
    prov = os.environ.get("BC_IA_PROVEEDOR", "ninguno").lower().strip()
    base = DEFAULTS.get(prov, {})
    return {
        "proveedor": prov,
        "clave": os.environ.get("BC_IA_CLAVE", ""),
        "modelo": os.environ.get("BC_IA_MODELO") or base.get("modelo", ""),
        "url": os.environ.get("BC_IA_URL") or base.get("url", ""),
        "anonimizar": os.environ.get("BC_IA_ANONIMIZAR", "si").lower() not in ("no", "0", "false"),
        "max_caracteres": int(os.environ.get("BC_IA_MAX_CARACTERES", "60000")),
    }


def activa():
    return config()["proveedor"] not in ("", "ninguno", "no")


def anonimizar(texto):
    """Tapa datos identificatorios antes de enviarlos afuera. Devuelve (texto, tabla)."""
    tabla = {}
    contador = {}

    def tapar(tipo, valor):
        if valor in tabla:
            return tabla[valor]
        contador[tipo] = contador.get(tipo, 0) + 1
        marca = f"[{tipo}_{contador[tipo]}]"
        tabla[valor] = marca
        return marca

    for tipo, nombre in (("EXPEDIENTE", "documento_gde"), ("CUIT", "cuit"), ("CBU", "cbu"),
                         ("CORREO", "email")):
        for m in sorted(set(patrones.PATRONES[nombre].findall(texto)), key=len, reverse=True):
            valor = m if isinstance(m, str) else m[0]
            texto = texto.replace(valor, tapar(tipo, valor))
    texto = re.sub(r"\b\d{1,2}\.\d{3}\.\d{3}\b", lambda m: tapar("DNI", m.group(0)), texto)
    return texto, {v: k for k, v in tabla.items()}


def restaurar(texto, tabla):
    for marca, valor in tabla.items():
        texto = texto.replace(marca, valor)
    return texto


def _post(url, cuerpo, cabeceras, timeout=120):
    req = urllib.request.Request(url, data=json.dumps(cuerpo).encode("utf-8"),
                                 headers={"Content-Type": "application/json", **cabeceras})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detalle = e.read().decode("utf-8", errors="ignore")[:300]
        raise RuntimeError(f"La IA respondió con error {e.code}: {detalle}") from None
    except urllib.error.URLError as e:
        raise RuntimeError(f"No se pudo conectar con la IA ({e.reason}). Revisá BC_IA_URL.") from None


def preguntar(prompt, sistema=SISTEMA, conf=None):
    """Envía la pregunta al proveedor configurado y devuelve el texto de la respuesta."""
    c = conf or config()
    prov = c["proveedor"]
    if prov in ("", "ninguno", "no"):
        raise RuntimeError("No hay IA configurada. Copiá .env.ejemplo como .env y completalo.")
    tabla = {}
    if c["anonimizar"] and prov != "local":
        prompt, tabla = anonimizar(prompt)
    prompt = prompt[: c["max_caracteres"]]

    if prov == "anthropic":
        r = _post(c["url"], {"model": c["modelo"], "max_tokens": 2000, "system": sistema,
                             "messages": [{"role": "user", "content": prompt}]},
                  {"x-api-key": c["clave"], "anthropic-version": "2023-06-01"})
        texto = "".join(b.get("text", "") for b in r.get("content", []))
    elif prov == "gemini":
        url = c["url"].replace("{modelo}", c["modelo"])
        r = _post(url, {"systemInstruction": {"parts": [{"text": sistema}]},
                        "contents": [{"parts": [{"text": prompt}]}]},
                  {"x-goog-api-key": c["clave"]})
        texto = "".join(p.get("text", "") for p in r["candidates"][0]["content"]["parts"])
    else:  # local, openai, openrouter y cualquier servicio compatible con OpenAI
        cab = {"Authorization": f"Bearer {c['clave']}"} if c["clave"] else {}
        r = _post(c["url"], {"model": c["modelo"], "temperature": 0,
                             "messages": [{"role": "system", "content": sistema},
                                          {"role": "user", "content": prompt}]}, cab)
        texto = r["choices"][0]["message"]["content"]
    return restaurar(texto, tabla)


def extraer_campos(texto, preguntas, conf=None):
    """preguntas: {campo: 'qué buscar'}. Devuelve {campo: valor o None}."""
    lista = "\n".join(f'- "{k}": {v}' for k, v in preguntas.items())
    prompt = (f"Del siguiente expediente, extraé estos datos y devolvé SOLO un JSON con esas claves. "
              f"Si un dato no está, poné null.\n{lista}\n\nEXPEDIENTE:\n{texto}")
    respuesta = preguntar(prompt, conf=conf)
    m = re.search(r"\{.*\}", respuesta, flags=re.S)
    if not m:
        return {k: None for k in preguntas}
    try:
        datos = json.loads(m.group(0))
    except json.JSONDecodeError:
        return {k: None for k in preguntas}
    return {k: (str(datos.get(k)).strip() if datos.get(k) not in (None, "", "null") else None)
            for k in preguntas}


def resumir_expediente(texto, conf=None):
    prompt = ("Resumí este expediente para quien tiene que dictaminar o firmar: qué se pide, quién, "
              "por cuánto, qué documentos hay, qué FALTA y qué inconsistencias ves (montos, fechas, "
              "CUIT, nombres). Usá viñetas cortas.\n\nEXPEDIENTE:\n" + texto)
    return preguntar(prompt, conf=conf)
