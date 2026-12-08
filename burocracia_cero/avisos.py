"""Avisos por Telegram (opcional): expedientes demorados y resultados de controles.

Cada usuario crea su propio bot con @BotFather y pone en su .env:
  BC_TELEGRAM_TOKEN=...      token del bot
  BC_TELEGRAM_CHAT=...       su número de chat (se ve escribiéndole a @userinfobot)
El programa solo ENVÍA mensajes a ese chat. No recibe órdenes.
"""

import json
import os
import urllib.parse
import urllib.request

from .ia import cargar_env


def configurado():
    cargar_env()
    return bool(os.environ.get("BC_TELEGRAM_TOKEN") and os.environ.get("BC_TELEGRAM_CHAT"))


def enviar(texto):
    if not configurado():
        raise RuntimeError("Falta BC_TELEGRAM_TOKEN o BC_TELEGRAM_CHAT en el .env")
    url = f"https://api.telegram.org/bot{os.environ['BC_TELEGRAM_TOKEN']}/sendMessage"
    partes = [texto[i:i + 3900] for i in range(0, len(texto), 3900)] or [""]
    for parte in partes:
        datos = urllib.parse.urlencode({"chat_id": os.environ["BC_TELEGRAM_CHAT"], "text": parte}).encode()
        with urllib.request.urlopen(urllib.request.Request(url, data=datos), timeout=30) as r:
            if not json.loads(r.read().decode()).get("ok"):
                raise RuntimeError("Telegram no aceptó el mensaje")
    return True


def texto_demorados(filas):
    demorados = [f for f in filas if f["demorado"]]
    if not demorados:
        return f"Bandeja al día: {len(filas)} expedientes, ninguno demorado."
    lineas = [f"Bandeja: {len(demorados)} demorados de {len(filas)}"]
    lineas += [f"- {f['expediente']}: {f['dias']} días" for f in demorados[:40]]
    return "\n".join(lineas)
