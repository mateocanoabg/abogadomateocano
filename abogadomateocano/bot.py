"""Usar la herramienta desde el celular, por Telegram. Solo o en equipo.

Dos formas (ver docs/BOT_EQUIPO.md):
A) Cada persona con su propio bot: en el .env, AMC_TELEGRAM_TOKEN y AMC_TELEGRAM_CHAT.
B) Un bot compartido por la oficina: el dueño suma a su equipo en AMC_TELEGRAM_EQUIPO
   ("id:Nombre:rol" separados por coma; roles: colega o lector). Cada integrante le habla
   al bot en privado. El dueño ve un resumen de lo que usa cada uno (se les avisa al entrar).

    python -m abogadomateocano bot

Seguridad:
- Solo responde al dueño y a los integrantes cargados por el dueño en su .env, y solo por chat privado.
  En un grupo no contesta órdenes de nadie (todo quedaría a la vista de todos).
- El equipo no se cambia desde Telegram: solo desde el .env de la PC.
- No abre puertos: es la PC la que le pregunta a Telegram si hay mensajes.
- No ejecuta comandos de la PC ni abre sistemas: solo las funciones de abajo.
- Los archivos que llegan se guardan en TuUsuario/abogadomateocano/celular.
- Registro de uso sin contenido (quién, qué función, cuándo) en TuUsuario/abogadomateocano/uso_bot.csv.

Órdenes (también con los botones de /menu):
  /menu                     botones grandes, sin escribir órdenes
  /plazo 05/12/2026 10      vencimiento de 10 días hábiles
  /claro <texto>            sugerencias de lenguaje claro
  /tapar <texto>            tapa datos personales
  /pase                     lista de pases; /pase <clave> arma uno
  /antiguedad 01/03/2015    años, meses y días hasta hoy (o agregá otra fecha)
  /dato 20-12345678-6       controla un CUIT, CUIL, CBU o DNI
  /astreintes 10000 01/11/2026 [hasta]   cuánto se acumuló
  /regimen 15/09/2026       qué código rige según la fecha
  /bandeja                  resumen de la bitácora
  /recetas                  qué documentos se pueden armar
  /planilla <receta>        te manda la planilla vacía de esa receta
  /ayudame                  le avisa al dueño que necesitás ayuda
  Enviar un Word o PDF      lo revisa. Con una palabra en el texto del archivo hace otra cosa:
                            tapar, claro, norma, auditar, contrato <tipo>
  Enviar una planilla       arma un documento por fila con la receta elegida (/usar <receta>)
Solo el dueño: /equipo (quiénes usan el bot) y /uso (qué usó cada uno).
"""

import csv
import datetime as dt
import json
import os
import re
import time
import uuid
import urllib.parse
import urllib.request

from . import AUTOR, anonimizar, bitacora, claridad, contratos, extraer, lote, pases, plazos, validar
from .ia import cargar_env

BASE = os.path.join(os.path.expanduser("~"), "abogadomateocano")
CARPETA = os.path.join(BASE, "celular")
USO = os.path.join(BASE, "uso_bot.csv")
MAX_ARCHIVO = 15 * 1024 * 1024
MAX_FILAS = 100  # filas por planilla enviada por el celular
CLAVES_ARCHIVO = ("tapar", "claro", "norma", "auditar", "contrato")

# qué puede hacer cada rol (el dueño puede todo)
LECTOR = {"/start", "/ayuda", "/help", "/menu", "/plazo", "/antiguedad", "/dato", "/claro", "/pase",
          "/regimen", "/astreintes", "/ayudame"}
COLEGA = LECTOR | {"/tapar", "/recetas", "/usar", "/planilla", "/tipo", "/bandeja", "archivo"}
SOLO_DUENO = {"/equipo", "/uso"}

MENU = [[("Calcular un plazo", "plazo"), ("Revisar un archivo", "archivo")],
        [("Texto de pase", "pase"), ("Controlar CUIT o CBU", "dato")],
        [("Lenguaje claro", "claro"), ("Tapar datos", "tapar")],
        [("Antigüedad", "antiguedad"), ("Necesito ayuda", "ayudame")]]
PIDE = {"plazo": "Escribí la fecha de notificación y los días hábiles. Ejemplo: 05/12/2026 10",
        "dato": "Escribí el CUIT, CUIL, CBU o DNI.",
        "claro": "Pegá el texto.",
        "tapar": "Pegá el texto (o enviá el archivo con la palabra tapar).",
        "antiguedad": "Escribí la fecha desde (y si querés, la fecha hasta). Ejemplo: 01/03/2015",
        "archivo": "Enviame el Word o PDF. Si querés otra cosa, escribí una palabra al enviarlo: "
                   "tapar, claro, norma, auditar o contrato."}


AYUDA = __doc__.split("Órdenes (también con los botones de /menu):")[1].split("Solo el dueño")[0]


def _nombre_cabecera(ruta):
    """Nombre de archivo seguro para la cabecera del envío (sin comillas ni saltos de línea)."""
    nombre = os.path.basename(ruta)
    return "".join("_" if c in '"\\\r\n' or ord(c) < 32 else c for c in nombre) or "archivo"


def _nombre_seguro(nombre):
    # no os.path.basename: en Windows "a:b.pdf" se lee como unidad de disco y se pierde "a"
    nombre = re.split(r"[\\/]", nombre or "archivo")[-1]
    nombre = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "_", nombre).strip(". ") or "archivo"
    if re.match(r"(?i)^(con|prn|aux|nul|com\d|lpt\d)(\.|$)", nombre):
        nombre = "_" + nombre
    return nombre[:120]


def leer_equipo(texto, descartes=None):
    """'111:Ana:colega,222:Juan:lector' -> {'111': ('Ana', 'colega'), ...}.

    Sin rol, o con un rol desconocido, queda como lector (el que menos puede). Lo mal escrito
    se deja afuera y se anota en descartes, para avisarlo al arrancar.
    """
    equipo = {}
    for parte in (texto or "").split(","):
        if not parte.strip():
            continue
        campos = [c.strip() for c in parte.split(":")]
        if len(campos) >= 2 and campos[0].isdigit() and int(campos[0]) > 0:
            rol = (campos[2] if len(campos) > 2 else "lector").lower()
            equipo[campos[0]] = (campos[1] or campos[0], rol if rol in ("colega", "lector") else "lector")
        elif descartes is not None:
            descartes.append(parte.strip())
    return equipo


class Quien:
    def __init__(self, uid, chat, nombre, rol):
        self.uid, self.chat, self.nombre, self.rol = str(uid), str(chat), nombre, rol

    def puede(self, orden):
        if self.rol == "dueño":
            return True
        if orden in SOLO_DUENO:
            return False
        return orden in (COLEGA if self.rol == "colega" else LECTOR)


class Bot:
    def __init__(self, token=None, chat=None, usuario=None, equipo=None):
        cargar_env()
        self.token = token or os.environ.get("AMC_TELEGRAM_TOKEN", "")
        self.chat = str(chat or os.environ.get("AMC_TELEGRAM_CHAT", ""))
        # quién puede dar órdenes: por defecto el mismo id del chat (chat privado). En un grupo, poné tu id.
        self.usuario = str(usuario or os.environ.get("AMC_TELEGRAM_USUARIO", "") or self.chat)
        if not self.token or not self.chat:
            raise SystemExit("Falta AMC_TELEGRAM_TOKEN o AMC_TELEGRAM_CHAT en el .env (ver docs/IA_Y_AVISOS.md)")
        self.descartes = []
        self.equipo = equipo if equipo is not None else leer_equipo(os.environ.get("AMC_TELEGRAM_EQUIPO", ""), self.descartes)
        self.equipo.pop(self.usuario, None)
        self.espejo = os.environ.get("AMC_TELEGRAM_ESPEJO", "resumen").lower()  # resumen, no
        # el dueño se atiende siempre por su chat privado (su id), aunque AMC_TELEGRAM_CHAT sea un grupo de avisos
        self.dueno = Quien(self.usuario, self.usuario, os.environ.get("AMC_TELEGRAM_NOMBRE", "el dueño"), "dueño")
        self.offset = 0
        self.estado = {}  # por usuario: tipo, receta, espera
        os.makedirs(CARPETA, exist_ok=True)

    # compatibilidad con la versión de una sola persona
    @property
    def tipo(self):
        return self._est(self.dueno)["tipo"]

    @property
    def receta(self):
        return self._est(self.dueno)["receta"]

    def _est(self, quien):
        return self.estado.setdefault(quien.uid, {"tipo": "", "receta": "", "espera": ""})

    # --- Telegram ------------------------------------------------------------
    def _api(self, metodo, datos=None, timeout=40):
        url = f"https://api.telegram.org/bot{self.token}/{metodo}"
        cuerpo = urllib.parse.urlencode(datos or {}).encode()
        with urllib.request.urlopen(urllib.request.Request(url, data=cuerpo), timeout=timeout) as r:  # nosec B310
            return json.loads(r.read().decode())

    def decir(self, texto, chat=None, botones=None):
        chat = chat or self.chat
        partes = [texto[i:i + 3900] for i in range(0, max(len(texto), 1), 3900)]
        for n, parte in enumerate(partes):
            datos = {"chat_id": chat, "text": parte}
            if botones and n == len(partes) - 1:
                datos["reply_markup"] = json.dumps({"inline_keyboard": [
                    [{"text": t, "callback_data": d} for t, d in fila] for fila in botones]})
            self._api("sendMessage", datos)

    def mandar_archivo(self, ruta, chat=None):
        base = os.path.realpath(CARPETA)
        if os.path.commonpath([os.path.realpath(ruta), base]) != base:
            raise PermissionError("Solo se envían archivos de la carpeta del celular.")
        limite = "----amc" + str(int(time.time()))
        with open(ruta, "rb") as f:
            contenido = f.read()
        cuerpo = (f"--{limite}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{chat or self.chat}\r\n"
                  f"--{limite}\r\nContent-Disposition: form-data; name=\"document\"; filename=\"{_nombre_cabecera(ruta)}\"\r\n"
                  "Content-Type: application/octet-stream\r\n\r\n").encode() + contenido + f"\r\n--{limite}--\r\n".encode()
        req = urllib.request.Request(f"https://api.telegram.org/bot{self.token}/sendDocument", data=cuerpo,
                                     headers={"Content-Type": f"multipart/form-data; boundary={limite}"})
        urllib.request.urlopen(req, timeout=60).read()  # nosec B310

    def bajar(self, doc):
        if int(doc.get("file_size") or 0) > MAX_ARCHIVO:
            raise ValueError("El archivo pesa más de 15 MB")
        info = self._api("getFile", {"file_id": doc["file_id"]})["result"]
        destino = os.path.join(CARPETA, f"{uuid.uuid4().hex[:12]}_{_nombre_seguro(doc.get('file_name'))}")
        url = f"https://api.telegram.org/file/bot{self.token}/{info['file_path']}"
        with urllib.request.urlopen(url, timeout=60) as r:  # nosec B310
            contenido = r.read(MAX_ARCHIVO + 1)
        if len(contenido) > MAX_ARCHIVO:
            raise ValueError("El archivo pesa más de 15 MB")
        with open(destino, "wb") as f:
            f.write(contenido)
        return destino

    # --- quién es ------------------------------------------------------------
    def identificar(self, msg):
        """Devuelve Quien o None (mensaje ajeno: se ignora sin responder)."""
        chat, de = msg.get("chat") or {}, msg.get("from") or {}
        cid, uid = str(chat.get("id")), str(de.get("id"))
        privado = cid == uid and chat.get("type", "private") == "private"
        if not privado:
            return None  # en grupos no responde órdenes de nadie: todo lo que contesta queda a la vista
        if uid == self.usuario:
            return self.dueno
        if uid in self.equipo:
            nombre, rol = self.equipo[uid]
            return Quien(uid, cid, nombre, rol)
        return None

    def anotar(self, quien, accion, permitido=True):
        """Registro de uso sin contenido: fecha, quién, rol, función, si se permitió."""
        nuevo = not os.path.exists(USO)
        try:
            with open(USO, "a", newline="", encoding="utf-8") as f:
                w = csv.writer(f, delimiter=";")
                if nuevo:
                    w.writerow(["fecha", "quien", "rol", "funcion", "permitido"])
                w.writerow([dt.datetime.now().strftime("%d/%m/%Y %H:%M"), quien.nombre, quien.rol, accion,
                            "si" if permitido else "no"])
        except OSError:
            pass
        if quien.rol != "dueño" and self.espejo != "no":
            try:
                self.decir(f"[{quien.nombre}] usó: {accion}" + ("" if permitido else " (no permitido)"), self.dueno.chat)
            except Exception:  # nosec B110
                pass

    # --- órdenes -----------------------------------------------------------
    def responder(self, texto, quien=None):
        quien = quien or self.dueno
        est = self._est(quien)
        texto = (texto or "").strip()
        if texto.startswith("/"):
            est["espera"] = ""  # una orden nueva cancela el botón que quedó esperando
        elif texto and est["espera"]:
            texto = f"/{est['espera']} {texto}"
            est["espera"] = ""
        orden, _, resto = texto.partition(" ")
        orden = orden.split("@")[0].lower()
        resto = resto.strip()
        if quien.rol != "dueño" and not orden.startswith("/"):
            return self.menu_texto(quien)
        if not quien.puede(orden):
            self.anotar(quien, orden, False)
            return "Esa función no está habilitada para vos. Escribí /menu."
        if orden.startswith("/"):
            self.anotar(quien, orden)
        if orden in ("/start", "/ayuda", "/help"):
            aviso = ("" if quien.rol == "dueño" else
                     f"\nHola {quien.nombre}. Este bot es de {self.dueno.nombre}: "
                     "él o ella ve un resumen de las funciones que usás (no el contenido).")
            return AYUDA + f"\nabogadomateocano, creado por el {AUTOR}." + aviso
        if orden == "/menu":
            return self.menu_texto(quien)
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
        if orden == "/astreintes":
            from . import causas
            p = resto.split()
            return causas.astreintes(p[0], p[1], p[2] if len(p) > 2 else None)["texto"]
        if orden == "/regimen":
            from . import causas
            return causas.regimen(resto)
        if orden == "/claro":
            return claridad.informe(claridad.revisar(resto))
        if orden == "/tapar":
            return anonimizar.tapar_texto(resto)[0]
        if orden == "/pase":
            if not resto:
                return "\n".join(f"{k}: {v.get('descripcion', '')}" for k, v in pases.cargar().items())
            return pases.armar_pase(resto, {})
        if orden == "/ayudame":
            if quien.rol != "dueño":
                self.decir(f"{quien.nombre} pide ayuda por el bot.", self.dueno.chat)
            return f"Listo, le avisé a {self.dueno.nombre}. Si querés contarle qué pasa, escribile directamente."
        if orden == "/bandeja":
            filas = bitacora.informe()
            mirar = [f for f in filas if f["demorado"]]
            return f"{len(filas)} expedientes; {len(mirar)} para mirar.\n" + "\n".join(
                f"- {f['expediente']}: {f['dias']} días" for f in mirar[:30])
        if orden == "/tipo":
            est["tipo"] = resto
            return f"Listo: el próximo archivo se revisa como contrato '{resto}'." if resto else "Tipo borrado."
        if orden == "/recetas":
            from .mcp_servidor import _recetas
            return "\n".join(f"{k}: {n}" for k, (_, n) in sorted(_recetas().items()))
        if orden in ("/usar", "/planilla"):
            from .mcp_servidor import _recetas
            recetas = _recetas()
            if resto not in recetas:
                return "No conozco esa receta. Mirá /recetas."
            est["receta"] = resto
            if orden == "/planilla":
                ruta = lote.planilla_vacia(recetas[resto][0], os.path.join(CARPETA, f"planilla_{resto}.xlsx"))
                self.mandar_archivo(ruta, quien.chat)
                return "Completá una fila por documento y enviámela."
            return f"Listo: las planillas que envíes se arman con '{resto}'."
        if orden == "/equipo":
            if not self.equipo:
                return "Usás el bot solo. Para sumar a alguien: AMC_TELEGRAM_EQUIPO en el .env (ver docs/BOT_EQUIPO.md)."
            return "Equipo (se cambia en el .env):\n" + "\n".join(f"- {n} ({r})" for n, r in self.equipo.values())
        if orden == "/uso":
            return self.resumen_uso()
        if quien.rol != "dueño":
            return self.menu_texto(quien)
        return "No entendí. Escribí /ayuda o /menu."

    def menu_texto(self, quien):
        return "MENU"  # marca: correr() lo cambia por el mensaje con botones

    def boton(self, dato, quien):
        """Un botón del menú: pide el dato que falta y queda esperando la respuesta."""
        est = self._est(quien)
        if dato == "pase":
            if not quien.puede("/pase"):
                self.anotar(quien, "/pase", False)
                return "Esa función no está habilitada para vos.", None
            claves = list(pases.cargar().items())[:12]
            return "Elegí el pase:", [[(v.get("descripcion", k)[:30] or k, "p:" + k)] for k, v in claves]
        if dato.startswith("p:"):
            return self.responder("/pase " + dato[2:], quien), None
        if dato == "ayudame":
            return self.responder("/ayudame", quien), None
        orden = "/" + dato if dato != "archivo" else "archivo"
        if not quien.puede(orden):
            self.anotar(quien, dato, False)
            return "Esa función no está habilitada para vos.", None
        est["espera"] = dato if dato != "archivo" else ""
        return PIDE.get(dato, "Escribí lo que necesitás."), None

    def archivo(self, doc, quien=None, pedido=""):
        quien = quien or self.dueno
        if not quien.puede("archivo"):
            self.anotar(quien, "archivo", False)
            return "Enviar archivos no está habilitado para vos."
        est = self._est(quien)
        ruta = self.bajar(doc)
        pedido = (pedido or "").strip().lower()
        clave = pedido.split()[0] if pedido else ""
        self.anotar(quien, "archivo " + (clave if clave in CLAVES_ARCHIVO else "revisar"))
        if ruta.lower().endswith((".xlsx", ".csv")):
            if not est["receta"]:
                return "Primero elegí la receta con /usar <receta>."
            if len(lote.leer_planilla(ruta)) > MAX_FILAS:
                return f"Por el celular se arman hasta {MAX_FILAS} filas por planilla. Para más, usá la PC."
            from .mcp_servidor import _recetas
            res, resumen = lote.armar_lote(_recetas()[est["receta"]][0], ruta, ruta + "_salida")
            for r in res:
                for d in r["documentos"]:
                    self.mandar_archivo(os.path.join(r["carpeta"], d), quien.chat)
            return f"{len(res)} documentos armados. Alertas: {sum(len(r['alertas']) for r in res)}."
        if pedido.startswith("tapar"):
            destino, _, n = anonimizar.anonimizar_archivo(ruta, ruta + "_salida")
            self.mandar_archivo(destino, quien.chat)
            return f"{n} datos tapados. La tabla para volver atrás quedó solo en la PC."
        texto = "\n".join(p.texto for p in extraer.leer(ruta))
        if pedido.startswith("claro"):
            return claridad.informe(claridad.revisar(texto))
        if pedido.startswith("norma"):
            from . import legislar
            av = legislar.controlar_norma(texto)
            salida = ruta + "_observaciones.docx"
            legislar.observaciones_docx(texto, av, salida)
            self.mandar_archivo(salida, quien.chat)
            return legislar.informe_norma(av)
        if pedido.startswith("auditar"):
            from . import auditar
            return auditar.informe(auditar.auditar([ruta]))
        tipo = pedido.split(None, 1)[1] if pedido.startswith("contrato") and " " in pedido else est["tipo"]
        salida = []
        if tipo:
            salida.append(contratos.informe(contratos.revisar_contrato(texto, tipo)))
        alertas = validar.revisar_texto(texto)
        salida.append(f"Controles: {len(alertas)}")
        salida += [f"! {a}" for a in alertas]
        return "\n".join(salida)

    def resumen_uso(self, ultimos=20):
        if not os.path.exists(USO):
            return "Todavía no hay uso registrado."
        with open(USO, encoding="utf-8") as f:
            filas = list(csv.reader(f, delimiter=";"))[1:]
        cuenta = {}
        for fila in filas:
            if len(fila) >= 5:
                c = cuenta.setdefault(fila[1], [0, 0])
                c[0] += 1
                c[1] += fila[4] == "no"
        lineas = [f"- {n}: {t} pedidos ({r} no permitidos)" for n, (t, r) in cuenta.items()]
        lineas.append("Últimos:")
        lineas += [f"{x[0]} {x[1]}: {x[3]}" for x in filas[-ultimos:] if len(x) >= 4]
        return "\n".join(lineas)

    # --- bucle -----------------------------------------------------------------
    def _atender(self, u):
        if u.get("callback_query"):
            cq = u["callback_query"]
            msg = dict(cq.get("message") or {})
            msg["from"] = cq.get("from")
            quien = self.identificar(msg)
            try:
                self._api("answerCallbackQuery", {"callback_query_id": cq.get("id")})
            except Exception:  # nosec B110
                pass
            if not quien:
                return
            texto, botones = self.boton(str(cq.get("data", ""))[:64], quien)
            return self._enviar(quien, texto, botones)
        msg = u.get("message") or {}
        quien = self.identificar(msg)
        if not quien:
            return  # mensajes de otros: se ignoran sin responder
        if msg.get("document"):
            respuesta = self.archivo(msg["document"], quien, msg.get("caption", ""))
        else:
            respuesta = self.responder(msg.get("text", ""), quien)
        self._enviar(quien, respuesta)

    def _enviar(self, quien, texto, botones=None):
        if texto == "MENU":
            return self.decir("¿Qué necesitás?", quien.chat, MENU)
        self.decir(texto, quien.chat, botones)

    def correr(self):
        extra = f" y a {len(self.equipo)} integrantes del equipo" if self.equipo else ""
        print(f"Bot activo. Responde al dueño{extra}, solo por chat privado. Cerrá esta ventana para apagarlo.")
        if self.descartes:
            print(f"Aviso: en AMC_TELEGRAM_EQUIPO hay {len(self.descartes)} entradas mal escritas que no se cargaron: "
                  + ", ".join(self.descartes))
        while True:
            try:
                r = self._api("getUpdates", {"offset": self.offset, "timeout": 30}, timeout=45)
            except Exception:
                time.sleep(5)
                continue
            for u in r.get("result", []):
                self.offset = u["update_id"] + 1
                try:
                    self._atender(u)
                except Exception as e:
                    quien = self.identificar((u.get("message") or (u.get("callback_query") or {}).get("message") or {}))
                    try:
                        if quien and quien.rol != "dueño":
                            self.decir(f"No pude con eso. Ya le avisé a {self.dueno.nombre}.", quien.chat)
                            self.decir(f"[{quien.nombre}] falló un pedido: {type(e).__name__}", self.dueno.chat)
                        elif quien:
                            # sin el texto del error: puede traer rutas de la PC
                            self.decir(f"No pude con eso ({type(e).__name__}). Revisá el pedido o probalo en la PC.", quien.chat)
                    except Exception:  # nosec B110
                        pass


def main():
    Bot().correr()
