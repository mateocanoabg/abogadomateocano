"""Usar la herramienta desde el celular, por Telegram.

Cada usuario crea su propio bot con @BotFather y pone en el .env su token y su
número de chat (AMC_TELEGRAM_TOKEN y AMC_TELEGRAM_CHAT). Después corre:

    python -m abogadomateocano bot

Seguridad:
- Solo responde al chat configurado. Cualquier otro mensaje se ignora.
- No abre puertos: es la PC la que le pregunta a Telegram si hay mensajes.
- No ejecuta comandos de la PC ni abre sistemas: solo las funciones de abajo.
- Los archivos que mandás se guardan en TuUsuario/abogadomateocano/celular.

Órdenes:
  /plazo 05/12/2026 10      vencimiento de 10 días hábiles
  /claro <texto>            sugerencias de lenguaje claro
  /tapar <texto>            tapa datos personales
  /pase                     lista de pases; /pase <clave> arma uno
  /antiguedad 01/03/2015    años, meses y días hasta hoy (o agregá otra fecha)
  /dato 20-12345678-6       controla un CUIT, CUIL, CBU o DNI
  /bandeja                  resumen de la bitácora
  /recetas                  qué documentos se pueden armar
  /planilla <receta>        te manda la planilla vacía de esa receta
  Enviar un Word o PDF      lo revisa (si es contrato: /tipo <tipo> antes)
  Enviar una planilla       arma un documento por fila con la última receta elegida (/usar <receta>)
"""

import json
import os
import time
import urllib.parse
import urllib.request

from . import AUTOR, anonimizar, bitacora, claridad, contratos, extraer, lote, pases, plazos, validar
from .ia import cargar_env

CARPETA = os.path.join(os.path.expanduser("~"), "abogadomateocano", "celular")
MAX_ARCHIVO = 15 * 1024 * 1024


def _nombre_cabecera(ruta):
    """Nombre de archivo seguro para la cabecera del envío (sin comillas ni saltos de línea)."""
    nombre = os.path.basename(ruta)
    return "".join("_" if c in '"\\\r\n' or ord(c) < 32 else c for c in nombre) or "archivo"


class Bot:
    def __init__(self, token=None, chat=None, usuario=None):
        cargar_env()
        self.token = token or os.environ.get("AMC_TELEGRAM_TOKEN", "")
        self.chat = str(chat or os.environ.get("AMC_TELEGRAM_CHAT", ""))
        # quién puede dar órdenes: por defecto el mismo id del chat (chat privado). En un grupo, poné tu id.
        self.usuario = str(usuario or os.environ.get("AMC_TELEGRAM_USUARIO", "") or self.chat)
        if not self.token or not self.chat:
            raise SystemExit("Falta AMC_TELEGRAM_TOKEN o AMC_TELEGRAM_CHAT en el .env (ver docs/IA_Y_AVISOS.md)")
        self.offset = 0
        self.tipo = ""
        self.receta = ""
        os.makedirs(CARPETA, exist_ok=True)

    def _api(self, metodo, datos=None, timeout=40):
        url = f"https://api.telegram.org/bot{self.token}/{metodo}"
        cuerpo = urllib.parse.urlencode(datos or {}).encode()
        with urllib.request.urlopen(urllib.request.Request(url, data=cuerpo), timeout=timeout) as r:  # nosec B310
            return json.loads(r.read().decode())

    def decir(self, texto):
        for i in range(0, max(len(texto), 1), 3900):
            self._api("sendMessage", {"chat_id": self.chat, "text": texto[i:i + 3900]})

    def mandar_archivo(self, ruta):
        limite = "----amc" + str(int(time.time()))
        with open(ruta, "rb") as f:
            contenido = f.read()
        cuerpo = (f"--{limite}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{self.chat}\r\n"
                  f"--{limite}\r\nContent-Disposition: form-data; name=\"document\"; filename=\"{_nombre_cabecera(ruta)}\"\r\n"
                  "Content-Type: application/octet-stream\r\n\r\n").encode() + contenido + f"\r\n--{limite}--\r\n".encode()
        req = urllib.request.Request(f"https://api.telegram.org/bot{self.token}/sendDocument", data=cuerpo,
                                     headers={"Content-Type": f"multipart/form-data; boundary={limite}"})
        urllib.request.urlopen(req, timeout=60).read()  # nosec B310

    def bajar(self, doc):
        if int(doc.get("file_size") or 0) > MAX_ARCHIVO:
            raise ValueError("El archivo pesa más de 15 MB")
        info = self._api("getFile", {"file_id": doc["file_id"]})["result"]
        nombre = os.path.basename(doc.get("file_name") or "archivo").replace("..", "_")
        destino = os.path.join(CARPETA, f"{int(time.time())}_{nombre}")
        url = f"https://api.telegram.org/file/bot{self.token}/{info['file_path']}"
        with urllib.request.urlopen(url, timeout=60) as r, open(destino, "wb") as f:  # nosec B310
            f.write(r.read(MAX_ARCHIVO + 1))
        return destino

    # --- órdenes -----------------------------------------------------------
    def responder(self, texto):
        orden, _, resto = (texto or "").strip().partition(" ")
        orden = orden.split("@")[0].lower()
        resto = resto.strip()
        if orden in ("/start", "/ayuda", "/help"):
            return __doc__.split("Órdenes:")[1] + f"\nabogadomateocano, creado por el {AUTOR}."
        if orden == "/plazo":
            fecha, dias = resto.split()[:2]
            return plazos.informe(plazos.leer_fecha(fecha), int(dias))
        if orden == "/antiguedad":
            from . import utilidades
            partes = resto.split()
            hasta = plazos.leer_fecha(partes[1]) if len(partes) > 1 else None
            return utilidades.texto_antiguedad(plazos.leer_fecha(partes[0]), hasta)
        if orden == "/dato":
            from . import utilidades
            return "\n".join(utilidades.controlar_dato(v) for v in resto.split()) or "Escribí /dato y el número."
        if orden == "/claro":
            return claridad.informe(claridad.revisar(resto))
        if orden == "/tapar":
            return anonimizar.tapar_texto(resto)[0]
        if orden == "/pase":
            if not resto:
                return "\n".join(f"{k}: {v.get('descripcion', '')}" for k, v in pases.cargar().items())
            return pases.armar_pase(resto, {})
        if orden == "/bandeja":
            filas = bitacora.informe()
            mirar = [f for f in filas if f["demorado"]]
            return f"{len(filas)} expedientes; {len(mirar)} para mirar.\n" + "\n".join(
                f"- {f['expediente']}: {f['dias']} días" for f in mirar[:30])
        if orden == "/tipo":
            self.tipo = resto
            return f"Listo: el próximo archivo se revisa como contrato '{resto}'." if resto else "Tipo borrado."
        if orden == "/recetas":
            from .mcp_servidor import _recetas
            return "\n".join(f"{k}: {n}" for k, (_, n) in sorted(_recetas().items()))
        if orden in ("/usar", "/planilla"):
            from .mcp_servidor import _recetas
            recetas = _recetas()
            if resto not in recetas:
                return "No conozco esa receta. Mirá /recetas."
            self.receta = resto
            if orden == "/planilla":
                ruta = lote.planilla_vacia(recetas[resto][0], os.path.join(CARPETA, f"planilla_{resto}.xlsx"))
                self.mandar_archivo(ruta)
                return "Completá una fila por documento y enviámela."
            return f"Listo: las planillas que envíes se arman con '{resto}'."
        return "No entendí. Escribí /ayuda."

    def archivo(self, doc):
        ruta = self.bajar(doc)
        if ruta.lower().endswith((".xlsx", ".csv")):
            if not self.receta:
                return "Primero elegí la receta con /usar <receta>."
            from .mcp_servidor import _recetas
            res, resumen = lote.armar_lote(_recetas()[self.receta][0], ruta, ruta + "_salida")
            for r in res:
                for d in r["documentos"]:
                    self.mandar_archivo(os.path.join(r["carpeta"], d))
            return f"{len(res)} documentos armados. Alertas: {sum(len(r['alertas']) for r in res)}."
        texto = "\n".join(p.texto for p in extraer.leer(ruta))
        salida = []
        if self.tipo:
            salida.append(contratos.informe(contratos.revisar_contrato(texto, self.tipo)))
        alertas = validar.revisar_texto(texto)
        salida.append(f"Controles: {len(alertas)}")
        salida += [f"! {a}" for a in alertas]
        return "\n".join(salida)

    def correr(self):
        print(f"Bot activo. Solo responde al chat {self.chat}. Cerrá esta ventana para apagarlo.")
        while True:
            try:
                r = self._api("getUpdates", {"offset": self.offset, "timeout": 30}, timeout=45)
            except Exception:
                time.sleep(5)
                continue
            for u in r.get("result", []):
                self.offset = u["update_id"] + 1
                msg = u.get("message") or {}
                if (str((msg.get("chat") or {}).get("id")) != self.chat
                        or str((msg.get("from") or {}).get("id")) != self.usuario):
                    continue  # mensajes de otros: se ignoran sin responder
                try:
                    respuesta = self.archivo(msg["document"]) if msg.get("document") else self.responder(msg.get("text", ""))
                except Exception as e:
                    respuesta = f"No pude: {e}"
                self.decir(respuesta)


def main():
    Bot().correr()
