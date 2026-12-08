"""Panel web local: la app para usar todo desde el navegador.

python -m abogadomateocano panel     abre http://127.0.0.1:8765/

Solo atiende pedidos de la propia PC (127.0.0.1). Los pedidos que hacen algo son
POST con un encabezado propio, así una página de otro sitio no puede mandarlos.
Los archivos subidos y los documentos armados quedan en TuUsuario/abogadomateocano/trabajos.
Solo librería estándar.
"""

import argparse
import json
import os
import re
import secrets
import threading
import webbrowser
from email.parser import BytesParser
from email.policy import default as politica
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import quote, unquote

from . import AUTOR, CONTACTO, WEB, __version__, armar, bitacora, contratos, documentos, extraer, ia, pases, validar
from . import anonimizar, chat, claridad, indice, lote, plazos, preguntar, utilidades
from .recetas import NO_RECETAS, Receta

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TRABAJOS = os.path.join(os.path.expanduser("~"), "abogadomateocano", "trabajos")
HOSTS_OK = {"127.0.0.1", "localhost", "[::1]"}
MAX_SUBIDA = 80 * 1024 * 1024
MAX_PARTES = 40
TOKEN = secrets.token_urlsafe(24)  # cambia en cada arranque: solo lo conoce la página servida


def _recetas():
    salida = []
    for carpeta in ("recetas", "recetas_comunidad", "mis_recetas"):
        base = os.path.join(RAIZ, carpeta)
        for raiz, _, archivos in os.walk(base):
            for a in sorted(archivos):
                if a.endswith(".yaml") and a not in NO_RECETAS:
                    ruta = os.path.join(raiz, a)
                    try:
                        r = Receta(ruta)
                        salida.append({"id": os.path.relpath(ruta, RAIZ).replace("\\", "/"),
                                       "nombre": r.nombre, "descripcion": r.descripcion,
                                       "campos": {k: (v or {}).get("pregunta", k) for k, v in r.campos.items()}})
                    except Exception:
                        continue
    # La más usada primero
    salida.sort(key=lambda r: (not r["id"].endswith("resolucion_y_dictamen.yaml"), r["id"]))
    return salida


def _ruta_receta(rid):
    base = os.path.realpath(RAIZ)
    ruta = os.path.realpath(os.path.join(base, str(rid or "")))
    dentro = False
    for carpeta in ("recetas", "recetas_comunidad", "mis_recetas"):
        c = os.path.join(base, carpeta)
        try:
            dentro = dentro or (os.path.commonpath([c, ruta]) == c and ruta != c)
        except ValueError:  # otra unidad de disco en Windows
            pass
    if not dentro or not ruta.lower().endswith(".yaml") or not os.path.isfile(ruta):
        raise ValueError("Receta inválida")
    return ruta


def _nombre_seguro(nombre):
    nombre = os.path.basename(nombre or "archivo")
    nombre = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "_", nombre).strip(". ")
    return nombre or "archivo"


def _nuevo_trabajo():
    tid = secrets.token_hex(6)
    carpeta = os.path.join(TRABAJOS, tid)
    os.makedirs(os.path.join(carpeta, "entrada"), exist_ok=True)
    return tid, carpeta


class Manejador(BaseHTTPRequestHandler):
    server_version = "abogadomateocano"

    def log_message(self, *a):
        pass

    def _host_ok(self):
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        return self.client_address[0] in ("127.0.0.1", "::1") and host in HOSTS_OK

    def _json(self, datos, codigo=200):
        cuerpo = json.dumps(datos, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def _leer(self):
        try:
            largo = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            raise ValueError("Tamaño de envío inválido")
        if largo < 0:
            raise ValueError("Tamaño de envío inválido")
        if largo > MAX_SUBIDA:
            raise ValueError("Archivo demasiado grande")
        return self.rfile.read(largo)

    def _formulario(self):
        """Devuelve (campos, archivos) de un POST multipart."""
        crudo = self._leer()
        tipo = self.headers.get("Content-Type", "")
        if "multipart/form-data" not in tipo:
            return json.loads(crudo or b"{}"), []
        if len(tipo) > 300:
            raise ValueError("Encabezado inválido")
        msg = BytesParser(policy=politica).parsebytes(
            b"Content-Type: " + tipo.encode() + b"\r\n\r\n" + crudo)
        campos, archivos = {}, []
        for n, parte in enumerate(msg.iter_parts()):
            if n >= MAX_PARTES:
                raise ValueError("Demasiados archivos en un solo envío")
            nombre = parte.get_param("name", header="content-disposition")
            archivo = parte.get_filename()
            contenido = parte.get_payload(decode=True) or b""
            if archivo:
                archivos.append((_nombre_seguro(archivo), contenido))
            elif nombre:
                campos[nombre] = contenido.decode("utf-8", errors="ignore")
        return campos, archivos

    def do_GET(self):
        if not self._host_ok():
            return self.send_error(403)
        if self.path.split("?")[0] == "/":
            from urllib.parse import parse_qs, urlsplit
            if (parse_qs(urlsplit(self.path).query).get("t") or [""])[0] != TOKEN:
                aviso = "Abrí el panel desde el programa (iniciar_windows.bat o el comando panel).".encode("utf-8")
                self.send_response(403)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(len(aviso)))
                self.end_headers()
                return self.wfile.write(aviso)
            cuerpo = PAGINA.replace("{{TOKEN}}", TOKEN).replace("{{VERSION}}", __version__).replace("{{AUTOR}}", AUTOR) \
                .replace("{{CONTACTO}}", CONTACTO).replace("{{WEB}}", WEB).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Security-Policy", "default-src 'self' 'unsafe-inline'; object-src 'none'; "
                             "base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            return self.wfile.write(cuerpo)
        if self.path.split("?")[0] == "/chat":
            from urllib.parse import parse_qs, urlsplit
            if (parse_qs(urlsplit(self.path).query).get("t") or [""])[0] != TOKEN:
                return self.send_error(403)
            cuerpo = _pagina_chat().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Security-Policy", "default-src 'self' 'unsafe-inline'; object-src 'none'; "
                             "base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            return self.wfile.write(cuerpo)
        if self.path == "/api/estado":
            if not secrets.compare_digest(self.headers.get("X-BC", ""), TOKEN):
                return self.send_error(403)
            conf = ia.config()
            return self._json({
                "recetas": _recetas(),
                "contratos": {k: v.get("nombre", k) for k, v in contratos.cargar().get("tipos", {}).items()},
                "pases": {k: v.get("descripcion", "") for k, v in pases.cargar().items()},
                "ia": {"proveedor": conf["proveedor"], "modelo": conf["modelo"], "activa": ia.activa(),
                       "anonimiza": conf["anonimizar"]},
                "bandeja": bitacora.informe(),
                "tramites": __import__("abogadomateocano.auditar", fromlist=["tramites"]).tramites(),
            })
        from urllib.parse import parse_qs, urlsplit
        partes = urlsplit(self.path)
        m = re.fullmatch(r"/descargar/([0-9a-f]{12})/(.+)", partes.path)
        if m:
            if not secrets.compare_digest((parse_qs(partes.query).get("t") or [""])[0], TOKEN):
                return self.send_error(403)
            nombre = _nombre_seguro(unquote(m.group(2)))
            base = os.path.realpath(os.path.join(TRABAJOS, m.group(1), "salida"))
            ruta = os.path.realpath(os.path.join(base, nombre))
            if os.path.dirname(ruta) != base or not os.path.isfile(ruta):
                return self.send_error(404)
            with open(ruta, "rb") as f:
                datos = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Disposition", "attachment; filename*=UTF-8''" + quote(nombre))
            self.send_header("Content-Length", str(len(datos)))
            self.end_headers()
            return self.wfile.write(datos)
        self.send_error(404)

    def do_POST(self):
        origen = self.headers.get("Origin", "")
        if (not self._host_ok() or not secrets.compare_digest(self.headers.get("X-BC", ""), TOKEN)
                or self.headers.get("Sec-Fetch-Site") == "cross-site"
                or (origen and origen.split("//")[-1].rsplit(":", 1)[0] not in HOSTS_OK)):
            return self.send_error(403)
        try:
            campos, archivos = self._formulario()
            rutas = []
            tid, carpeta = _nuevo_trabajo()
            for nombre, contenido in archivos:
                ruta = os.path.join(carpeta, "entrada", nombre)
                with open(ruta, "wb") as f:
                    f.write(contenido)
                rutas.append(ruta)
            if self.path == "/api/armar":
                datos = json.loads(campos.get("datos") or "{}")
                datos = {k: v for k, v in datos.items() if str(v).strip() and "[COMPLETAR" not in str(v)}
                res = armar.armar(_ruta_receta(campos["receta"]), rutas, datos,
                                  os.path.join(carpeta, "salida"), autor=campos.get("autor", ""))
                with open(res["informe"], encoding="utf-8") as f:
                    informe = f.read()
                return self._json({
                    "trabajo": tid,
                    "generados": [os.path.basename(g) for g in res["generados"]] + ["CONTROL.txt"],
                    "alertas": res["alertas"], "informe": informe,
                    "valores": {k: v for k, v in res["valores"].items() if not isinstance(v, list)},
                    "origen": res["origen"],
                })
            if self.path == "/api/revisar":
                salida = []
                for ruta in rutas:
                    texto = "\n".join(p.texto for p in extraer.leer(ruta))
                    bloque = {"archivo": os.path.basename(ruta), "alertas": validar.revisar_texto(texto)}
                    if campos.get("tipo"):
                        bloque["contrato"] = contratos.revisar_contrato(texto, campos["tipo"])
                    salida.append(bloque)
                return self._json({"resultados": salida})
            if self.path == "/api/comparar":
                if len(rutas) != 2:
                    raise ValueError("Elegí exactamente dos archivos: la versión 1 y la versión 2")
                cambios = documentos.comparar(rutas[0], rutas[1])
                os.makedirs(os.path.join(carpeta, "salida"), exist_ok=True)
                with open(os.path.join(carpeta, "salida", "comparacion.html"), "w", encoding="utf-8") as f:
                    f.write(documentos.informe_html(rutas[0], rutas[1], cambios))
                return self._json({"trabajo": tid, "cantidad": len(cambios),
                                   "cambios": [{"tipo": t, "a": a, "b": b} for t, a, b in cambios[:200]]})
            if self.path == "/api/limpiar":
                os.makedirs(os.path.join(carpeta, "salida"), exist_ok=True)
                listos = []
                for ruta in rutas:
                    destino = os.path.join(carpeta, "salida", os.path.basename(ruta))
                    documentos.limpiar(ruta, destino, campos.get("autor", ""))
                    listos.append(os.path.basename(destino))
                return self._json({"trabajo": tid, "generados": listos})
            if self.path == "/api/resumir":
                texto = "\n".join(p.texto for p in extraer.leer_varios(rutas))
                return self._json({"resumen": ia.resumir_expediente(texto)})
            if self.path == "/api/bandeja":
                res = bitacora.registrar_bandeja(campos.get("texto", ""))
                res["informe"] = bitacora.informe(dias_alerta=int(campos.get("dias") or 5))
                return self._json(res)
            salida = os.path.join(carpeta, "salida")
            os.makedirs(salida, exist_ok=True)
            if self.path == "/api/planilla_vacia":
                rid = os.path.splitext(os.path.basename(campos["receta"]))[0]
                ruta = lote.planilla_vacia(_ruta_receta(campos["receta"]), os.path.join(salida, f"planilla_{rid}.xlsx"))
                return self._json({"trabajo": tid, "generados": [os.path.basename(ruta)]})
            if self.path == "/api/lote":
                if len(rutas) != 1:
                    raise ValueError("Subí una sola planilla (.xlsx o .csv)")
                res, resumen = lote.armar_lote(_ruta_receta(campos["receta"]), rutas[0], os.path.join(carpeta, "lote"),
                                               campos.get("autor", ""))
                import zipfile
                zip_ruta = os.path.join(salida, "documentos.zip")
                with zipfile.ZipFile(zip_ruta, "w", zipfile.ZIP_DEFLATED) as z:
                    for raiz, _, arch in os.walk(os.path.join(carpeta, "lote")):
                        for a in arch:
                            z.write(os.path.join(raiz, a), os.path.relpath(os.path.join(raiz, a), os.path.join(carpeta, "lote")))
                return self._json({"trabajo": tid, "generados": ["documentos.zip"],
                                   "filas": [{"fila": r["fila"], "documentos": r["documentos"], "alertas": r["alertas"]} for r in res]})
            if self.path == "/api/chat":
                acc = campos.get("accion", "")
                if acc == "plazo":
                    return self._json(chat.plazo(campos.get("fecha", ""), campos.get("dias", "")))
                if acc == "dato":
                    return self._json(chat.dato(campos.get("valor", "")[:2000]))
                if acc == "revisar":
                    return self._json(chat.revisar(campos.get("texto", "")[:200000], campos.get("tipo", "")))
                if acc == "tapar":
                    return self._json(chat.tapar(campos.get("texto", "")[:200000]))
                if acc == "presc_lista":
                    return self._json({"lista": chat.prescripcion_lista()})
                if acc == "presc":
                    return self._json(chat.prescripcion(campos.get("n", "0"), campos.get("fecha", "")))
                if acc == "clausulas":
                    return self._json(chat.clausulas(campos.get("texto", "")[:200000]))
                if acc == "cobro":
                    return self._json(chat.cobro(campos.get("papeles", "")[:500]))
                if acc == "carta":
                    return self._json(chat.carta(campos.get("fecha", ""), campos.get("plazo", "")[:100]))
                if acc == "datos":
                    return self._json(chat.datos(campos.get("si", "")[:300], campos.get("no", "")[:300]))
                if acc == "leer":
                    if not rutas:
                        return self._json({"error": "No llegó el archivo."})
                    return self._json({"texto": "\n".join(p.texto for p in extraer.leer(rutas[0]))[:200000]})
                return self._json({"error": "No entendí el pedido."}, 400)
            if self.path == "/api/plazo":
                return self._json({"texto": plazos.informe(plazos.leer_fecha(campos["fecha"]), int(campos["dias"]))})
            if self.path == "/api/preguntar":
                return self._json({"resultados": preguntar.preguntar(rutas, campos.get("pregunta", ""), 6)})
            if self.path == "/api/indice":
                filas = indice.filas(rutas)
                indice.guardar_csv(filas, os.path.join(salida, "indice_expediente.csv"))
                return self._json({"trabajo": tid, "resumen": indice.resumen(filas), "filas": filas[:400],
                                   "generados": ["indice_expediente.csv"]})
            if self.path == "/api/claro":
                texto = campos.get("texto") or "\n".join(p.texto for p in extraer.leer_varios(rutas))
                return self._json({"texto": claridad.informe(claridad.revisar(texto))})
            if self.path == "/api/tapar":
                listos = []
                for ruta in rutas:
                    d, t, _ = anonimizar.anonimizar_archivo(ruta, salida)
                    listos += [os.path.basename(d), os.path.basename(t)]
                return self._json({"trabajo": tid, "generados": listos})
            if self.path == "/api/foliar":
                pdfs = [r for r in rutas if r.lower().endswith(".pdf")]
                if not pdfs:
                    raise ValueError("Subí uno o más PDF")
                _, a, b = utilidades.foliar(pdfs, os.path.join(salida, "foliado.pdf"), int(campos.get("desde") or 1),
                                            solo_impares=campos.get("dorso") == "1")
                return self._json({"trabajo": tid, "generados": ["foliado.pdf"], "texto": f"Fojas {a} a {b}."})
            if self.path == "/api/pdf":
                hechos = [utilidades.word_a_pdf(r, salida) for r in rutas if r.lower().endswith(".docx")]
                if not hechos:
                    raise ValueError("Subí uno o más Word (.docx)")
                return self._json({"trabajo": tid, "generados": [os.path.basename(h) for h in hechos]})
            if self.path == "/api/word":
                hechos, avisos = [], []
                for r in rutas:
                    if r.lower().endswith(".pdf"):
                        d, n, o, v = utilidades.pdf_a_word(r, salida)
                        hechos.append(d)
                        if v:
                            avisos.append(f"{os.path.basename(r)}: sin texto legible en las páginas {', '.join(map(str, v))}")
                if not hechos:
                    raise ValueError("Subí uno o más PDF")
                return self._json({"trabajo": tid, "generados": [os.path.basename(h) for h in hechos],
                                   "texto": " ".join(avisos)})
            if self.path == "/api/separar":
                pdfs = [r for r in rutas if r.lower().endswith(".pdf")]
                if len(pdfs) != 1:
                    raise ValueError("Subí un solo PDF")
                hechos = utilidades.separar_pdf(pdfs[0], salida, campos.get("rangos") or None)
                return self._json({"trabajo": tid, "generados": [os.path.basename(h) for h in hechos]})
            if self.path == "/api/antiguedad":
                hasta = plazos.leer_fecha(campos["hasta"]) if campos.get("hasta") else None
                return self._json({"texto": utilidades.texto_antiguedad(plazos.leer_fecha(campos["desde"]), hasta)})
            if self.path == "/api/dato":
                return self._json({"texto": "\n".join(utilidades.controlar_dato(x) for x in
                                                      (campos.get("valor") or "").split() if x.strip())})
            if self.path == "/api/calendario":
                eventos = []
                for r in rutas:
                    eventos += utilidades.leer_vencimientos(r)
                if campos.get("fecha") and campos.get("dias"):
                    vence, _ = plazos.Calendario().sumar(plazos.leer_fecha(campos["fecha"]), int(campos["dias"]))
                    eventos.append((vence, campos.get("titulo") or "Vencimiento", f"Plazo de {campos['dias']} días hábiles"))
                if not eventos:
                    raise ValueError("Cargá una planilla con columnas fecha y titulo, o un plazo")
                utilidades.vencimientos_ics(eventos, os.path.join(salida, "vencimientos.ics"))
                return self._json({"trabajo": tid, "generados": ["vencimientos.ics"], "texto": f"{len(eventos)} vencimientos."})
            if self.path == "/api/vencimientos":
                import datetime as _dt
                from . import causas, empresa
                if campos.get("ejemplo") == "1":
                    destino = os.path.join(salida, "vencimientos_ejemplo.csv")
                    with open(destino, "w", encoding="utf-8-sig", newline="") as f:
                        f.write(empresa.PLANILLA_EJEMPLO)
                    return self._json({"trabajo": tid, "generados": ["vencimientos_ejemplo.csv"]})
                if not rutas:
                    raise ValueError("Subí una planilla (.csv o .xlsx) con una fila por contrato")
                filas = empresa.leer_varias(rutas, causas.leer_planilla) if len(rutas) > 1 else causas.leer_planilla(rutas[0])
                hoy = plazos.leer_fecha(campos["hoy"]) if campos.get("hoy") else _dt.date.today()
                res = empresa.vencimientos(filas, hoy=hoy)
                empresa.guardar_vencimientos_csv(res, os.path.join(salida, "vencimientos_semaforo.csv"))
                return self._json({"trabajo": tid, "generados": ["vencimientos_semaforo.csv"],
                                   "texto": empresa.informe_vencimientos(res)})
            if self.path == "/api/norma":
                from . import legislar
                accion = campos.get("accion", "")
                if accion == "proyecto":
                    datos = {k: campos.get(k, "") for k in ("titulo", "jurisdiccion", "autoridad", "visto",
                                                           "considerandos", "norma_competencia", "articulado", "fundamentos")}
                    tipo = campos.get("tipo") or "decreto"
                    nombre = f"Proyecto de {tipo}.docx"
                    legislar.proyecto_docx(tipo, datos, os.path.join(salida, nombre))
                    return self._json({"trabajo": tid, "generados": [nombre]})
                textos_ = [legislar.leer_texto(r) for r in rutas]
                if campos.get("texto"):
                    textos_.insert(0, campos["texto"])
                if accion == "controlar":
                    if not textos_:
                        raise ValueError("Subí el proyecto o pegá el texto")
                    av = legislar.controlar_norma(textos_[0], campos.get("tipo", ""))
                    legislar.observaciones_docx(textos_[0], av, os.path.join(salida, "Observaciones.docx"))
                    return self._json({"trabajo": tid, "texto": legislar.informe_norma(av), "generados": ["Observaciones.docx"]})
                if len(textos_) != 2:
                    raise ValueError("Subí dos archivos: primero el texto vigente y después la modificatoria (o la versión nueva)")
                generados, avisos = [], []
                nuevo = textos_[1]
                if accion == "ordenar":
                    enc, arts, notas, avisos = legislar.aplicar_modificaciones(textos_[0], textos_[1],
                                                                              campos.get("nombre") or "la norma modificatoria")
                    legislar.texto_ordenado_docx(enc, arts, notas, os.path.join(salida, "Texto ordenado.docx"))
                    generados.append("Texto ordenado.docx")
                    nuevo = legislar.texto_plano(enc, arts)
                filas = legislar.cuadro(textos_[0], nuevo)
                legislar.cuadro_docx(filas, os.path.join(salida, "Cuadro comparativo.docx"))
                generados.append("Cuadro comparativo.docx")
                cambios = sum(1 for f in filas if f[3] != "sin cambios")
                return self._json({"trabajo": tid, "generados": generados,
                                   "texto": f"{cambios} artículos con cambios de {len(filas)}." +
                                            ("\n" + "\n".join("! " + a for a in avisos) if avisos else "")})
            if self.path == "/api/auditar":
                from . import auditar
                if not rutas:
                    raise ValueError("Subí todos los archivos del expediente")
                h = auditar.auditar(rutas, campos.get("tramite", ""), int(campos["anio"]) if campos.get("anio") else None)
                auditar.guardar_csv(h, os.path.join(salida, "hallazgos.csv"))
                return self._json({"trabajo": tid, "texto": auditar.informe(h), "generados": ["hallazgos.csv"]})
            if self.path == "/api/juicios":
                from . import causas
                accion = campos.get("accion", "")
                if accion == "caducidad":
                    if len(rutas) != 1:
                        raise ValueError("Subí una planilla con columnas causa, fuero y ultimo_impulso")
                    t = causas.tablero_caducidad(causas.leer_planilla(rutas[0]))
                    return self._json({"texto": causas.informe_caducidad(t)})
                if accion == "astreintes":
                    tope = float(campos["tope"]) if campos.get("tope") else None
                    return self._json({"texto": causas.astreintes(campos.get("monto", ""), campos.get("desde", ""),
                                                                  campos.get("hasta") or None, tope)["texto"]})
                if accion == "recurso":
                    texto = campos.get("texto") or "\n".join(p.texto for p in extraer.leer_varios(rutas))
                    return self._json({"texto": causas.informe_recurso(causas.revisar_recurso(texto, campos.get("tipo") or "extraordinario"))})
                if accion == "regimen":
                    return self._json({"texto": causas.regimen(campos.get("fecha", ""), campos.get("materia", ""))})
                raise ValueError("Acción desconocida")
            if self.path == "/api/pase":
                return self._json({"texto": pases.armar_pase(campos["clave"], campos.get("datos") or {})})
            self.send_error(404)
        except (ValueError, KeyError) as e:  # errores esperables: el mensaje es nuestro y se muestra
            self._json({"error": str(e).replace(RAIZ, "<programa>").replace(TRABAJOS, "<trabajos>")}, 400)
        except Exception:  # lo inesperado no muestra detalles internos
            self._json({"error": "Error interno. Corré 'diagnostico' y pedí ayuda."}, 400)


def _pagina_chat():
    ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chat.html")
    with open(ruta, encoding="utf-8") as f:
        h = f.read()
    h = re.sub(r"<!--EJ-->.*?<!--/EJ-->", "", h, flags=re.S)
    return h.replace("<title>Probá abogadomateocano sin instalar nada</title>", "<title>Asistente abogadomateocano</title>")


def servir(puerto=8765, abrir=True):
    os.makedirs(TRABAJOS, exist_ok=True)
    srv = ThreadingHTTPServer(("127.0.0.1", puerto), Manejador)
    url = f"http://127.0.0.1:{puerto}/?t={TOKEN}"
    print(f"abogadomateocano, creado por el {AUTOR}. Panel en {url}  (cerrá esta ventana para apagarlo)")
    if abrir:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--puerto", type=int, default=8765)
    p.add_argument("--sin-navegador", action="store_true")
    a = p.parse_args(argv)
    return servir(a.puerto, not a.sin_navegador)


PAGINA = r"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>abogadomateocano</title>
<style>
:root{--azul:#0e4a57;--azul2:#176e80;--naranja:#b4531a;--claro:#d9ecf1;--durazno:#fbe3cf;--rojo:#b3261e;--verde:#1e7b34}
*{box-sizing:border-box}body{margin:0;font-family:Inter,"Segoe UI",Arial,sans-serif;background:var(--claro);color:#12303a;font-size:18px;line-height:1.45}
header{background:var(--azul);color:#fff;padding:18px 22px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.marca{font-weight:900;font-size:26px;letter-spacing:1px;cursor:pointer}.marca span{color:#f4b48a}
header p{margin:0;font-size:15px;opacity:.85}
main{max-width:1020px;margin:22px auto;padding:0 14px}
section{display:none;background:#fff;border-radius:22px;padding:26px;box-shadow:0 2px 8px #0e4a5722}section.activo{display:block}
section#inicio{background:transparent;box-shadow:none;padding:0}
h2{margin:6px 0 20px;font-size:34px;font-weight:900;text-transform:uppercase;line-height:1.1;color:var(--azul)}
h2::after{content:"";display:block;width:84px;height:9px;border-radius:6px;background:var(--naranja);margin-top:12px}
h3{color:var(--azul);margin:26px 0 8px;font-size:21px}
.volver{border:0;background:var(--claro);color:var(--azul);font-weight:700;font-size:16px;padding:9px 16px;border-radius:999px;cursor:pointer;margin-bottom:14px}
.hero{background:var(--azul);color:#fff;border-radius:26px;padding:34px 32px;margin-bottom:22px;position:relative;overflow:hidden}
.hero::before{content:"";position:absolute;right:-90px;top:-110px;width:330px;height:330px;border:9px solid var(--azul2);border-radius:50%}
.pill{display:inline-block;background:var(--naranja);color:#fff;font-weight:800;font-size:15px;letter-spacing:.5px;padding:9px 16px;border-radius:12px;text-transform:uppercase}
.hero h1{margin:16px 0 8px;font-size:48px;line-height:1.03;font-weight:900;text-transform:uppercase;max-width:700px;position:relative}
.hero p{margin:0;font-size:21px;opacity:.95;position:relative}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.tarjeta{display:flex;flex-direction:column;align-items:flex-start;justify-content:flex-start;background:#fff;border:0;border-radius:22px;padding:20px;text-align:left;cursor:pointer;font-family:inherit;color:#12303a;box-shadow:0 2px 8px #0e4a5722;transition:transform .12s}
.tarjeta:hover{transform:translateY(-3px);box-shadow:0 8px 18px #0e4a5733}
.ico{width:64px;height:64px;border-radius:16px;background:var(--azul);display:flex;align-items:center;justify-content:center;margin-bottom:14px}
.ico svg{width:34px;height:34px;stroke:#fff;fill:none;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.tarjeta b{display:block;font-size:22px;font-weight:900;text-transform:uppercase;color:var(--azul);line-height:1.1}
.tarjeta span{display:block;margin-top:8px;font-size:17px}
.tarjeta em{display:inline-block;margin-top:12px;background:var(--claro);color:var(--azul);font-style:normal;font-weight:800;font-size:14px;padding:5px 11px;border-radius:8px}
.mas-t{margin:30px 0 10px;font-size:15px;letter-spacing:1px;color:var(--azul);text-transform:uppercase;font-weight:800}
.chips{display:flex;flex-wrap:wrap;gap:10px}
.chips button{border:0;background:#fff;color:var(--azul);font-weight:700;padding:11px 18px;border-radius:999px;cursor:pointer;font-size:16px;font-family:inherit;box-shadow:0 1px 4px #0e4a5722}
.chips button:hover{background:var(--azul);color:#fff}
.seguro{margin:26px 0 0;background:#fff;border-left:7px solid var(--azul2);border-radius:16px;padding:14px 18px;font-size:16px;color:var(--azul);font-weight:600}
label{display:block;font-weight:800;margin:18px 0 6px;color:var(--azul)}
select,input,textarea{width:100%;padding:13px;border:2px solid #c9dde3;border-radius:14px;font-size:17px;font-family:inherit;background:#fff}
select:focus,input:focus,textarea:focus{outline:0;border-color:var(--azul2)}
input[type=checkbox]{width:auto}input[type=file]{background:#f3f9fb;border-style:dashed}
textarea{min-height:140px;font-family:Consolas,monospace}
.btn{background:var(--azul);color:#fff;border:0;padding:16px 30px;border-radius:14px;font-size:19px;font-weight:800;cursor:pointer;margin-top:18px;font-family:inherit}
.btn:hover{background:var(--azul2)}
.alerta{color:var(--rojo)}.ok{color:var(--verde)}
p.alerta{background:#fdeceb;border-left:7px solid var(--rojo);padding:11px 15px;border-radius:12px;margin:8px 0}
p.ok{background:#e9f6ec;border-left:7px solid var(--verde);padding:11px 15px;border-radius:12px}
pre{white-space:pre-wrap;background:#f1f7f9;padding:14px 16px;border-radius:14px;font-size:17px;font-family:inherit;line-height:1.6;color:#12303a}
.banner{border-radius:16px;padding:16px 20px;font-size:21px;font-weight:800;margin:20px 0 10px}
.banner.mal{background:#fdecea;color:#8a1c14;border-left:8px solid var(--rojo)}.banner.bien{background:#e1f3e6;color:#145a25;border-left:8px solid var(--verde)}
.banner b{font-size:30px}
.gran{background:var(--azul);color:#fff;border-radius:18px;padding:20px 24px;margin:20px 0 12px}
.gran span{display:inline-block;background:var(--claro);color:var(--azul);font-weight:800;padding:5px 12px;border-radius:9px;font-size:15px}
.gran b{display:block;font-size:40px;font-weight:900;text-transform:uppercase;margin-top:8px;line-height:1.1}
table{width:100%;border-collapse:collapse}td{border-bottom:1px solid #e3eef1;padding:8px;vertical-align:top}td input{padding:8px}
a{color:var(--azul);font-weight:700;text-decoration:underline}
.origen{font-size:13px;color:#5b7780}footer{text-align:center;color:#46646d;font-size:14px;margin:28px 12px}
@media(max-width:820px){.grid{grid-template-columns:repeat(2,1fr)}.hero h1{font-size:36px}}
@media(max-width:520px){body{font-size:16px}.grid{grid-template-columns:1fr}.hero h1{font-size:31px}h2{font-size:27px}.marca{font-size:20px}section{padding:18px}}
</style></head><body>
<header><div class="marca" onclick="ver('inicio')">ABOGADO<span>MATEO</span>CANO</div><p>Creado por el {{AUTOR}} &middot; {{CONTACTO}}</p></header>
<main>
<section id="inicio"><div class="hero"><span class="pill">Gratis y en tu PC</span><h1>Armá y revisá documentos sin errores.</h1><p>Elegí una opción. Se hace en un minuto.</p></div>
<div class="grid"><a class="tarjeta" href="/chat?t={{TOKEN}}" style="text-decoration:none;background:var(--azul);color:#fff"><div class="ico" style="background:var(--azul2)"><svg viewBox="0 0 24 24"><path d="M4 5h16v11H9l-5 4z"/></svg></div><b style="color:#fff">Preguntale al asistente</b><span>Escribí o hablá: plazos, CUIT, revisar un Word.</span><em>Chat</em></a><button class="tarjeta" onclick="ver('armar')"><div class="ico"><svg viewBox="0 0 24 24"><path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 13h7M9 17h7"/></svg></div><b>Armar documentos</b><span>Subí el expediente y salen los Word.</span><em>1 minuto</em></button><button class="tarjeta" onclick="ver('revisar')"><div class="ico"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg></div><b>Revisar un contrato</b><span>Marca lo que falta y lo peligroso.</span><em>Antes de firmar</em></button><button class="tarjeta" onclick="ver('plazos')"><div class="ico"><svg viewBox="0 0 24 24"><rect x="4" y="5" width="16" height="15" rx="2"/><path d="M8 3v4M16 3v4M4 10h16"/></svg></div><b>Contar un plazo</b><span>Con fines de semana y feriados.</span><em>Sin errores de cuenta</em></button><button class="tarjeta" onclick="ver('buscar')"><div class="ico"><svg viewBox="0 0 24 24"><path d="M4 6h16M4 12h10M4 18h16"/><circle cx="18" cy="12" r="2"/></svg></div><b>Buscar en el expediente</b><span>En qué archivo y en qué página.</span><em>Sin internet</em></button><button class="tarjeta" onclick="ver('limpiar')"><div class="ico"><svg viewBox="0 0 24 24"><path d="M5 19l9-9M14 4l6 6-4 4-6-6z"/></svg></div><b>Limpiar antes de enviar</b><span>Sin autor ni datos ocultos.</span><em>Más prolijo</em></button><button class="tarjeta" onclick="ver('tapar')"><div class="ico"><svg viewBox="0 0 24 24"><rect x="4" y="10" width="16" height="10" rx="2"/><path d="M8 10V7a4 4 0 018 0v3"/></svg></div><b>Tapar datos personales</b><span>DNI, CUIT, CBU, correos y nombres.</span><em>Para compartir</em></button></div>
<div class="mas-t">Más herramientas</div><div class="chips" id="mas"></div>
<p class="seguro">Tus archivos no salen de tu computadora. El programa no entra al GDE ni pide claves.</p></section>
<section id="armar"><h2>Armar documentos</h2>
<label>1. Qué querés armar</label><select id="receta"></select><p id="desc" class="origen"></p>
<label>2. Archivos del expediente (PDF, Word o fotos)</label><input type="file" id="arch_armar" multiple>
<button class="btn" onclick="armarDocs()">3. Armar</button>
<div id="res_armar"></div></section>

<section id="planilla"><h2>Muchos documentos desde una planilla</h2>
<p>Notas, contratos, adendas o resoluciones: una fila de Excel = un documento.</p>
<label>1. Qué querés armar</label><select id="receta_lote"></select>
<button class="btn" onclick="planillaVacia()">2. Bajar la planilla vacía</button>
<label>3. Completala (una fila por documento) y subila</label><input type="file" id="arch_lote">
<button class="btn" onclick="armarLote()">4. Armar todos</button><div id="res_lote"></div></section>

<section id="plazos"><h2>Calcular un plazo</h2>
<label>Fecha de notificación (DD/MM/AAAA)</label><input id="fecha_plazo">
<label>Días hábiles</label><input id="dias_plazo" type="number" value="10">
<button class="btn" onclick="plazo()">Calcular</button><div id="res_plazo"></div></section>

<section id="buscar"><h2>Buscar en el expediente</h2>
<p>Sin IA y sin internet: te dice en qué archivo y página está lo que buscás.</p>
<label>Archivos del expediente</label><input type="file" id="arch_buscar" multiple>
<label>¿Qué buscás?</label><input id="pregunta" placeholder="por ejemplo: póliza de caución">
<button class="btn" onclick="buscar()">Buscar</button> <button class="btn" onclick="indiceExp()">Índice de todo el expediente</button>
<div id="res_buscar"></div></section>

<section id="claro"><h2>Lenguaje claro</h2>
<p>Para notas y resoluciones que lee la gente: marca lo que se puede decir más simple.</p>
<label>Pegá el texto</label><textarea id="texto_claro"></textarea><label>o subí el archivo</label><input type="file" id="arch_claro">
<button class="btn" onclick="claro()">Revisar</button><pre id="res_claro"></pre></section>

<section id="herramientas"><h2>Herramientas</h2>
<h3>Foliar PDF</h3><p>Une los PDF en el orden elegido y numera cada foja arriba a la derecha.</p>
<input type="file" id="arch_foliar" multiple accept=".pdf"><label>Empezar en la foja</label><input id="desde_foliar" type="number" value="1">
<label><input type="checkbox" id="dorso_foliar"> Numerar solo el frente (hojas impresas frente y dorso)</label>
<button class="btn" onclick="foliar()">Foliar</button><div id="res_foliar"></div>
<h3>Pasar Word a PDF</h3><p>Usa Microsoft Word o LibreOffice de esta PC.</p><input type="file" id="arch_pdf" multiple accept=".docx">
<button class="btn" onclick="apdf()">Convertir</button><div id="res_pdf"></div>
<h3>Pasar PDF a Word editable</h3><p>Sirve también para escaneos: lee el texto con OCR si la PC tiene Tesseract. Queda el texto de cada página, sin el diseño original.</p><input type="file" id="arch_word" multiple accept=".pdf">
<button class="btn" onclick="awordp()">Convertir a Word</button><div id="res_word"></div>
<h3>Separar un PDF</h3><input type="file" id="arch_separar" accept=".pdf"><label>Páginas (por ejemplo 1-3,4,5-9; vacío = una por archivo)</label><input id="rangos_separar">
<button class="btn" onclick="separar()">Separar</button><div id="res_separar"></div>
<h3>Antigüedad entre dos fechas</h3><label>Desde (DD/MM/AAAA)</label><input id="desde_ant"><label>Hasta (vacío = hoy)</label><input id="hasta_ant">
<button class="btn" onclick="antig()">Calcular</button><pre id="res_ant"></pre>
<h3>Controlar CUIT, CUIL, CBU o DNI</h3><label>Uno o varios, separados por espacio</label><input id="valor_dato">
<button class="btn" onclick="dato()">Controlar</button><pre id="res_dato"></pre>
<h3>Vencimientos al calendario</h3><p>Planilla con columnas fecha y titulo, o un plazo. Sale un archivo .ics que se abre con Outlook, Google Calendar o el celular, con aviso dos días antes.</p>
<input type="file" id="arch_cal" accept=".xlsx,.csv"><label>o fecha de notificación</label><input id="fecha_cal"><label>y días hábiles</label><input id="dias_cal" type="number"><label>Título</label><input id="titulo_cal">
<button class="btn" onclick="cal()">Armar calendario</button><div id="res_cal"></div></section>
<section id="tapar"><h2>Tapar datos personales</h2>
<p>Antes de publicar o compartir: tapa DNI, CUIT, CBU, correos, teléfonos, domicilios y nombres. La tabla privada sirve para volver atrás y no se comparte.</p>
<label>Archivos</label><input type="file" id="arch_tapar" multiple>
<button class="btn" onclick="tapar()">Tapar</button><div id="res_tapar"></div></section>

<section id="revisar"><h2>Revisar un contrato o documento</h2>
<label>Tipo de contrato (dejalo vacío si no es un contrato)</label><select id="tipo"></select>
<label>Archivo</label><input type="file" id="arch_revisar" multiple>
<button class="btn" onclick="revisar()">Revisar</button><div id="res_revisar"></div></section>

<section id="comparar"><h2>Comparar dos versiones de un documento</h2>
<p>Sirve para ver qué cambió entre dos versiones de un contrato o resolución (por ejemplo, si hay dos contratos distintos en el mismo expediente).</p>
<label>Elegí los dos archivos (primero la versión 1, después la 2)</label><input type="file" id="arch_comparar" multiple>
<button class="btn" onclick="comparar()">Comparar</button><div id="res_comparar"></div></section>

<section id="limpiar"><h2>Limpiar antes de enviar</h2>
<p>Saca del Word o PDF el autor, los comentarios y los datos ocultos, para enviarlo prolijo.</p>
<label>Autor que querés que figure (opcional)</label><input id="autor_limpio">
<label>Archivos</label><input type="file" id="arch_limpiar" multiple>
<button class="btn" onclick="limpiar()">Limpiar</button><div id="res_limpiar"></div></section>

<section id="bandeja"><h2>Bitácora de bandeja</h2>
<p>En el Escritorio Único: Ctrl+A y Ctrl+C sobre tus tareas. Pegalo acá:</p>
<textarea id="pegado"></textarea><label>Marcar para mirar desde (días)</label><input id="dias" type="number" value="5">
<button class="btn" onclick="bandeja()">Registrar</button><div id="res_bandeja"></div></section>

<section id="norma"><h2>Leyes, decretos, resoluciones y ordenanzas</h2>
<h3>Texto ordenado y cuadro comparativo</h3>
<p>Subí primero la norma vigente y después la que la modifica ("Sustitúyese el artículo 5°...", "Incorpórase...", "Derógase..."). Te devuelve el texto actualizado con una nota en cada cambio, y el cuadro de texto vigente contra texto nuevo. Si en vez de la modificatoria subís la versión nueva completa, elegí solo el cuadro.</p>
<input type="file" id="arch_norma" multiple><label>Cómo citar la modificatoria (por ejemplo "Ley 1234")</label><input id="nombre_norma">
<button class="btn" onclick="norma('ordenar')">Texto ordenado + cuadro</button> <button class="btn" onclick="norma('comparar')">Solo cuadro comparativo</button><div id="res_norma"></div>
<h3>Controlar un proyecto (técnica legislativa)</h3>
<p>Numeración, artículo de forma, remisiones a artículos que no existen, derogaciones genéricas, vigencia, autoridad de aplicación, reglamentación sin plazo, gasto sin financiamiento, plazos sin aclarar, sanciones sin procedimiento. Te da un Word con lo observado en rojo y la sugerencia en azul.</p>
<label>Tipo</label><select id="tipo_ctrl"><option value="">(adivinar)</option><option>ley</option><option>decreto</option><option>resolucion</option><option>ordenanza</option></select>
<input type="file" id="arch_ctrl"><label>o pegá el texto</label><textarea id="texto_ctrl"></textarea>
<button class="btn" onclick="controlNorma()">Controlar</button><div id="res_ctrl"></div>
<h3>Armar un proyecto</h3>
<label>Tipo</label><select id="tipo_proy"><option>decreto</option><option>resolucion</option><option>ley</option><option>ordenanza</option></select>
<label>Título</label><input id="p_titulo"><label>Provincia o municipio</label><input id="p_jurisdiccion"><label>Quién firma (decreto o resolución)</label><input id="p_autoridad">
<label>Visto</label><input id="p_visto"><label>Considerandos (uno por renglón)</label><textarea id="p_considerandos"></textarea>
<label>Norma que da competencia</label><input id="p_norma_competencia"><label>Articulado (un artículo por renglón, sin número)</label><textarea id="p_articulado"></textarea>
<label>Fundamentos (ley u ordenanza)</label><textarea id="p_fundamentos"></textarea>
<button class="btn" onclick="proyecto()">Armar el proyecto</button><div id="res_proy"></div></section>

<section id="empresas"><h2>Empresas: qué vence y cuándo avisar</h2>
<p>Subí una planilla con una fila por contrato, alquiler, póliza o habilitación (columnas como contraparte, tipo, inicio, fin, renovacion, preaviso, responsable, monto). Te marca qué venció, qué es crítico y hasta qué día hay que avisar que no se renueva.</p>
<label>Planilla (.csv o .xlsx)</label><input type="file" id="arch_venc" multiple accept=".csv,.xlsx">
<button class="btn" onclick="vencimientos()">Armar semáforo</button> <button class="btn" onclick="plantillaVenc()">Bajar planilla de ejemplo</button>
<div id="res_venc"></div></section>
<section id="auditar"><h2>Auditar un expediente</h2>
<p>Subí TODOS los archivos del expediente. Cruza los datos entre documentos: CUIT casi iguales, montos con ceros de más, montos totales distintos, fechas del año anterior, la ley anual de otro año, el mismo artículo con dos incisos, llamado mezclado con adjudicación, personería sin acreditar, constancias fiscales viejas y documentos que el trámite exige y no aparecen. Son indicios a verificar, con archivo y página.</p>
<label>Tipo de trámite (opcional)</label><select id="tramite"></select><label>Año del trámite (vacío = el más frecuente)</label><input id="anio_aud" type="number">
<input type="file" id="arch_aud" multiple><button class="btn" onclick="auditarExp()">Auditar</button><div id="res_aud"></div></section>

<section id="juicios"><h2>Juicios</h2>
<h3>Caducidad de instancia</h3><p>Planilla con columnas causa, fuero (primera, segunda, incidente...) y ultimo_impulso. Los plazos y ferias se cargan en recetas/caducidad.yaml.</p>
<input type="file" id="arch_cad" accept=".xlsx,.csv"><button class="btn" onclick="juicio('caducidad')">Ver tablero</button><pre id="res_cad"></pre>
<h3>Astreintes acumuladas</h3><label>Monto diario</label><input id="j_monto"><label>Desde (DD/MM/AAAA)</label><input id="j_desde"><label>Hasta (vacío = hoy)</label><input id="j_hasta"><label>Tope (opcional)</label><input id="j_tope" type="number">
<button class="btn" onclick="juicio('astreintes')">Calcular</button><pre id="res_ast"></pre>
<h3>Antes de presentar un recurso</h3><label>Tipo</label><select id="j_tipo"><option>extraordinario</option><option>casacion</option><option>apelacion</option></select>
<input type="file" id="arch_rec"><button class="btn" onclick="juicio('recurso')">Revisar</button><pre id="res_rec"></pre>
<h3>¿Qué código rige?</h3><label>Fecha del hecho o de inicio (DD/MM/AAAA)</label><input id="j_fecha">
<button class="btn" onclick="juicio('regimen')">Ver</button><pre id="res_reg"></pre></section>

<section id="pases"><h2>Textos de pase</h2><select id="pase"></select>
<button class="btn" onclick="pase()">Armar y copiar</button><pre id="res_pase"></pre></section>

<section id="ia"><h2>Leer el expediente con IA</h2><p id="estado_ia"></p>
<label>Archivos del expediente</label><input type="file" id="arch_ia" multiple>
<button class="btn" onclick="resumir()">Resumir y buscar faltantes</button><pre id="res_ia"></pre></section>
<section id="ayuda"><h2>Cómo se usa</h2>
<p><b>Armar:</b> elegís qué documento querés, subís los PDF del expediente y apretás Armar. Revisás el informe de control y, si un dato está mal, lo corregís en la tabla y apretás "Volver a armar".</p>
<p><b>Revisar contrato:</b> elegís el tipo de contrato y subís el archivo. Te dice qué falta, qué es peligroso y qué papeles pedir.</p>
<p><b>Comparar:</b> subís dos versiones y ves qué cambió, en rojo y verde.</p>
<p><b>Limpiar:</b> deja el archivo sin datos ocultos antes de enviarlo.</p>
<p><b>Bandeja:</b> copiás tu bandeja del GDE y la pegás. Te muestra cuántos días lleva cada expediente.</p>
<p><b>Pases:</b> elegís el pase y se copia solo. Lo pegás en el GDE con Ctrl+V.</p>
<p><b>Planilla:</b> bajás la planilla de lo que querés armar, la completás con una fila por documento y la subís. Te devuelve todos los Word juntos.</p>
<p><b>Plazos:</b> fecha de notificación y días hábiles. Saltea fines de semana y feriados nacionales; los asuetos locales se cargan en recetas/feriados_extra.yaml.</p>
<p><b>Buscar:</b> te dice en qué página del expediente está lo que buscás, o arma el índice de todo.</p>
<p><b>Lenguaje claro y Tapar datos:</b> para publicar o responder a la gente con textos simples y sin datos personales.</p>
<p><b>Leyes y decretos:</b> subís la ley vigente y la reforma, y te da el texto ordenado y el cuadro comparativo. También controla un proyecto y te da las observaciones en rojo y azul.</p>
<p><b>Auditar expediente:</b> subís todos los archivos y cruza los datos entre ellos. Son indicios para mirar, con archivo y página.</p>
<p><b>Juicios:</b> caducidad de instancia, astreintes, lista de control antes de recurrir y qué código rige.</p>
<p><b>Celular:</b> con un bot propio de Telegram podés usar varias funciones desde el teléfono (ver docs/CELULAR_E_IA.md).</p>
<p><b>IA:</b> opcional. Se configura una sola vez en el archivo .env (ver la guía en la carpeta docs).</p>
<p>Todo queda en tu computadora. El programa no entra al GDE ni pide claves.</p>
<p>¿Ideas o problemas? Escribí a {{CONTACTO}} o dejalo en GitHub, pestaña Issues.</p></section>
</main>
<footer>abogadomateocano {{VERSION}} &middot; libre y gratis &middot; creado por el {{AUTOR}} &middot; <a href="https://{{WEB}}" target="_blank" rel="noopener">{{WEB}}</a><br>
Ayuda a controlar, no reemplaza la lectura de quien firma.</footer>
<script>
const SEC={armar:"Armar",planilla:"Desde planilla",revisar:"Revisar contrato",plazos:"Plazos",buscar:"Buscar en el expediente",comparar:"Comparar versiones",limpiar:"Limpiar para enviar",bandeja:"Bandeja",pases:"Pases",claro:"Lenguaje claro",tapar:"Tapar datos",herramientas:"Herramientas",norma:"Leyes y decretos",auditar:"Auditar expediente",juicios:"Juicios",empresas:"Empresas",ia:"IA",ayuda:"Ayuda"};let EST={},ULT=null;
const PRINC=["armar","revisar","plazos","buscar","limpiar","tapar"];
const mas=document.getElementById("mas");
for(const k in SEC){if(PRINC.includes(k))continue;const b=document.createElement("button");b.textContent=SEC[k];b.onclick=()=>ver(k);mas.appendChild(b)}
document.querySelectorAll("section").forEach(sec=>{if(sec.id=="inicio")return;const v=document.createElement("button");v.className="volver";v.textContent="\u2190 Inicio";v.onclick=()=>ver("inicio");sec.prepend(v)});
function ver(k){document.querySelectorAll("section").forEach(x=>x.classList.toggle("activo",x.id==k));window.scrollTo(0,0)}
ver(SEC[location.hash.slice(1)]?location.hash.slice(1):"inicio");
function vistaTexto(t){const L=t.split("\n"),a=[],n=[];L.forEach(l=>{(/^(No se eligió provincia|Controlá asuetos|tu jurisdicción)/.test(l.trim())?n:a).push(l)});return `<pre>${esc(a.join("\n"))}</pre>`+(n.length?`<p class="origen">${esc(n.join(" "))}</p>`:"")}
function banner(n,txt){return n?`<div class="banner mal"><b>${n}</b> ${txt}</div>`:`<div class="banner bien">No encontré observaciones. Igual leelo antes de firmar.</div>`}
function esc(t){return String(t??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]))}
async function post(url,datos){const r=await fetch(url,{method:"POST",headers:{"X-BC":"{{TOKEN}}"},body:datos});return r.json()}
function opciones(sel,obj,vacio){sel.innerHTML=(vacio?`<option value="">${vacio===true?"(no es contrato)":vacio}</option>`:"")+
Object.entries(obj).map(([k,v])=>`<option value="${esc(k)}">${esc(v)}</option>`).join("")}
async function cargar(){EST=await (await fetch("/api/estado",{headers:{"X-BC":"{{TOKEN}}"}})).json();
const rs={};EST.recetas.forEach(r=>rs[r.id]=r.nombre);opciones(receta,rs);receta.onchange=()=>{desc.textContent=(EST.recetas.find(r=>r.id==receta.value)||{}).descripcion||""};receta.onchange();
opciones(receta_lote,rs);opciones(tipo,EST.contratos,true);opciones(tramite,EST.tramites||{},"(sin tipo de trámite)");opciones(pase,EST.pases);
estado_ia.innerHTML=EST.ia.activa?`IA configurada: <b>${esc(EST.ia.proveedor)}</b> (${esc(EST.ia.modelo)}). ${EST.ia.anonimiza&&EST.ia.proveedor!="local"?"Se tapan CUIT, DNI, CBU y correos antes de enviar.":""}`:
"No hay IA configurada. Copiá .env.ejemplo como .env y elegí el proveedor (puede ser una IA local gratis)."}
function archivos(id){const f=new FormData();for(const a of document.getElementById(id).files)f.append("archivos",a);return f}
async function armarDocs(datos){const f=datos?ULT.form:archivos("arch_armar");f.set("receta",receta.value);f.set("datos",JSON.stringify(datos||{}));
if(!datos)ULT={form:f};res_armar.innerHTML="Armando...";const r=await post("/api/armar",f);
if(r.error){res_armar.innerHTML=`<p class="alerta">${esc(r.error)}</p>`;return}
let h=banner(r.alertas.length,"cosas para mirar antes de firmar")+`<h3>Documentos listos</h3>`+r.generados.map(g=>`<p><a href="/descargar/${r.trabajo}/${encodeURIComponent(g)}?t={{TOKEN}}">${esc(g)}</a></p>`).join("");
h+=`<h3 class="${r.alertas.length?"alerta":"ok"}">Alertas: ${r.alertas.length}</h3>`+r.alertas.map(a=>`<p class="alerta">! ${esc(a)}</p>`).join("");
h+=`<h3>Datos usados (corregí y volvé a armar)</h3><table>`+Object.entries(r.valores).map(([k,v])=>
`<tr><td>${esc(k)}<div class="origen">${esc(r.origen[k]||"")}</div></td><td><input data-k="${esc(k)}" value="${esc(v)}"></td></tr>`).join("")+`</table>
<button class="btn" onclick="rearmar()">Volver a armar con estos datos</button>`;res_armar.innerHTML=h}
function rearmar(){const d={};document.querySelectorAll("#res_armar input").forEach(i=>d[i.dataset.k]=i.value);armarDocs(d)}
async function revisar(){const f=archivos("arch_revisar");f.set("tipo",tipo.value);res_revisar.innerHTML="Revisando...";const r=await post("/api/revisar",f);
if(r.error){res_revisar.innerHTML=`<p class="alerta">${esc(r.error)}</p>`;return}
res_revisar.innerHTML=banner(r.resultados.reduce((n,x)=>n+x.alertas.length+(x.contrato?x.contrato.faltan.length+x.contrato.alertas_rojas.length:0),0),"cosas para mirar antes de firmar")+r.resultados.map(x=>{let h=`<h3>${esc(x.archivo)}</h3>`;if(x.contrato){const c=x.contrato;
h+=`<p><b>Faltan (${c.faltan.length}):</b></p>`+c.faltan.map(a=>`<p class="alerta">! ${esc(a)}</p>`).join("")+
`<p><b>Preocupan (${c.alertas_rojas.length}):</b></p>`+c.alertas_rojas.map(a=>`<p class="alerta">! ${esc(a)}</p>`).join("")+
`<p><b>Documentos a pedir:</b></p>`+c.documentos.map(a=>`<p>[ ] ${esc(a)}</p>`).join("")}
return h+`<p><b>Otros controles (${x.alertas.length}):</b></p>`+x.alertas.map(a=>`<p class="alerta">! ${esc(a)}</p>`).join("")}).join("")}
async function bandeja(){const f=new FormData();f.set("texto",pegado.value);f.set("dias",dias.value);const r=await post("/api/bandeja",f);
if(r.error){res_bandeja.innerHTML=`<p class="alerta">${esc(r.error)}</p>`;return}pegado.value="";
res_bandeja.innerHTML=`<p>En bandeja: ${r.en_bandeja.length}. Entraron: ${r.entraron.length}. Salieron: ${r.salieron.length}.</p><table>`+
r.informe.map(x=>`<tr><td class="${x.demorado?"alerta":""}">${x.demorado?"PARA MIRAR ":""}${esc(x.expediente)}</td><td>${x.dias} días (desde ${esc(x.desde)})</td></tr>`).join("")+"</table>"}
async function pase(){const f=new FormData();f.set("clave",pase.value);const r=await post("/api/pase",f);res_pase.textContent=r.texto||r.error;
if(r.texto)navigator.clipboard?.writeText(r.texto)}
async function comparar(){res_comparar.innerHTML="Comparando...";const r=await post("/api/comparar",archivos("arch_comparar"));
if(r.error){res_comparar.innerHTML=`<p class="alerta">${esc(r.error)}</p>`;return}
res_comparar.innerHTML=`<h3>${r.cantidad} diferencias</h3><p><a href="/descargar/${r.trabajo}/comparacion.html?t={{TOKEN}}">Descargar el informe completo</a></p><table>`+
r.cambios.map(c=>`<tr><td><b>${esc(c.tipo)}</b></td><td class="alerta">${esc(c.a)}</td><td class="ok">${esc(c.b)}</td></tr>`).join("")+"</table>"}
async function limpiar(){const f=archivos("arch_limpiar");f.set("autor",autor_limpio.value);const r=await post("/api/limpiar",f);
if(r.error){res_limpiar.innerHTML=`<p class="alerta">${esc(r.error)}</p>`;return}
res_limpiar.innerHTML="<h3>Listos</h3>"+r.generados.map(g=>`<p><a href="/descargar/${r.trabajo}/${encodeURIComponent(g)}?t={{TOKEN}}">${esc(g)}</a></p>`).join("")}
async function resumir(){res_ia.textContent="Leyendo...";const r=await post("/api/resumir",archivos("arch_ia"));res_ia.textContent=r.resumen||r.error}
function enlaces(r){return r.generados.map(g=>`<p><a href="/descargar/${r.trabajo}/${encodeURIComponent(g)}?t={{TOKEN}}">${esc(g)}</a></p>`).join("")}
function error(div,r){if(r.error){div.innerHTML=`<p class="alerta">${esc(r.error)}</p>`;return true}return false}
async function vencimientos(){const f=archivos("arch_venc");const r=await post("/api/vencimientos",f);if(!error(res_venc,r))res_venc.innerHTML=`<pre>${esc(r.texto)}</pre>`+enlaces(r)}
async function plantillaVenc(){const f=new FormData();f.set("ejemplo","1");const r=await post("/api/vencimientos",f);if(!error(res_venc,r))res_venc.innerHTML=`<p>Planilla con datos ficticios. Cambiá las filas por las tuyas.</p>`+enlaces(r)}
async function planillaVacia(){const f=new FormData();f.set("receta",receta_lote.value);const r=await post("/api/planilla_vacia",f);if(!error(res_lote,r))res_lote.innerHTML=enlaces(r)}
async function armarLote(){const f=archivos("arch_lote");f.set("receta",receta_lote.value);res_lote.innerHTML="Armando...";const r=await post("/api/lote",f);
if(error(res_lote,r))return;res_lote.innerHTML=`<h3>${r.filas.length} filas</h3>`+enlaces(r)+"<table>"+r.filas.map(x=>`<tr><td>Fila ${x.fila}</td><td>${esc(x.documentos.join(", "))}</td><td class="${x.alertas.length?"alerta":"ok"}">${x.alertas.length} alertas<div class="origen">${esc(x.alertas.slice(0,5).join(" | "))}</div></td></tr>`).join("")+"</table>"}
async function plazo(){const f=new FormData();f.set("fecha",fecha_plazo.value);f.set("dias",dias_plazo.value);const r=await post("/api/plazo",f);const t=r.texto||r.error;const m=/VENCE\s*:?\s*(.+)/.exec(t);res_plazo.innerHTML=(m?`<div class="gran"><span>VENCE</span><b>${esc(m[1])}</b></div>`:"")+vistaTexto(t)}
async function buscar(){const f=archivos("arch_buscar");f.set("pregunta",pregunta.value);res_buscar.innerHTML="Buscando...";const r=await post("/api/preguntar",f);
if(error(res_buscar,r))return;res_buscar.innerHTML=r.resultados.length?r.resultados.map(x=>`<h3>${esc(x.origen)}</h3><pre>${esc(x.texto)}</pre>`).join(""):"<p>No encontré nada parecido.</p>"}
async function indiceExp(){res_buscar.innerHTML="Armando el índice...";const r=await post("/api/indice",archivos("arch_buscar"));
if(error(res_buscar,r))return;res_buscar.innerHTML=`<p>${esc(r.resumen)}</p>`+enlaces(r)+"<table>"+r.filas.map(x=>`<tr><td>${esc(x.archivo)} p. ${x.pagina}</td><td><b>${esc(x.tipo)}</b></td><td>${esc(x.documentos)}</td><td>${esc(x.fechas)}</td><td>${esc(x.montos)}</td></tr>`).join("")+"</table>"}
async function claro(){const f=archivos("arch_claro");f.set("texto",texto_claro.value);const r=await post("/api/claro",f);res_claro.textContent=r.texto||r.error}
async function norma(acc){const f=archivos("arch_norma");f.set("accion",acc);f.set("nombre",nombre_norma.value);res_norma.innerHTML="Trabajando...";const r=await post("/api/norma",f);if(!error(res_norma,r))res_norma.innerHTML=`<pre>${esc(r.texto)}</pre>`+enlaces(r)}
async function controlNorma(){const f=archivos("arch_ctrl");f.set("accion","controlar");f.set("tipo",tipo_ctrl.value);f.set("texto",texto_ctrl.value);res_ctrl.innerHTML="Controlando...";const r=await post("/api/norma",f);if(!error(res_ctrl,r))res_ctrl.innerHTML=`<pre>${esc(r.texto)}</pre>`+enlaces(r)}
async function proyecto(){const f=new FormData();f.set("accion","proyecto");f.set("tipo",tipo_proy.value);for(const k of ["titulo","jurisdiccion","autoridad","visto","considerandos","norma_competencia","articulado","fundamentos"])f.set(k,document.getElementById("p_"+k).value);const r=await post("/api/norma",f);if(!error(res_proy,r))res_proy.innerHTML=enlaces(r)}
async function auditarExp(){const f=archivos("arch_aud");f.set("tramite",tramite.value);f.set("anio",anio_aud.value);res_aud.innerHTML="Auditando (puede tardar)...";const r=await post("/api/auditar",f);if(!error(res_aud,r))res_aud.innerHTML=`<pre>${esc(r.texto)}</pre>`+enlaces(r)}
async function juicio(acc){const div={caducidad:res_cad,astreintes:res_ast,recurso:res_rec,regimen:res_reg}[acc];const f=acc=="caducidad"?archivos("arch_cad"):acc=="recurso"?archivos("arch_rec"):new FormData();f.set("accion",acc);f.set("monto",j_monto.value);f.set("desde",j_desde.value);f.set("hasta",j_hasta.value);f.set("tope",j_tope.value);f.set("tipo",j_tipo.value);f.set("fecha",j_fecha.value);const r=await post("/api/juicios",f);div.textContent=r.texto||r.error}
async function foliar(){const f=archivos("arch_foliar");f.set("desde",desde_foliar.value);f.set("dorso",dorso_foliar.checked?"1":"0");const r=await post("/api/foliar",f);if(!error(res_foliar,r))res_foliar.innerHTML=`<p>${esc(r.texto)}</p>`+enlaces(r)}
async function awordp(){const r=await post("/api/word",archivos("arch_word"));if(!error(res_word,r)){res_word.innerHTML=enlaces(r)+(r.texto?`<p class="a">${esc(r.texto)}</p>`:"")}}
async function apdf(){const r=await post("/api/pdf",archivos("arch_pdf"));if(!error(res_pdf,r))res_pdf.innerHTML=enlaces(r)}
async function separar(){const f=archivos("arch_separar");f.set("rangos",rangos_separar.value);const r=await post("/api/separar",f);if(!error(res_separar,r))res_separar.innerHTML=enlaces(r)}
async function antig(){const f=new FormData();f.set("desde",desde_ant.value);f.set("hasta",hasta_ant.value);const r=await post("/api/antiguedad",f);res_ant.textContent=r.texto||r.error}
async function dato(){const f=new FormData();f.set("valor",valor_dato.value);const r=await post("/api/dato",f);res_dato.textContent=r.texto||r.error}
async function cal(){const f=archivos("arch_cal");f.set("fecha",fecha_cal.value);f.set("dias",dias_cal.value);f.set("titulo",titulo_cal.value);const r=await post("/api/calendario",f);if(!error(res_cal,r))res_cal.innerHTML=`<p>${esc(r.texto)}</p>`+enlaces(r)}
async function tapar(){const r=await post("/api/tapar",archivos("arch_tapar"));if(!error(res_tapar,r))res_tapar.innerHTML="<h3>Listos</h3>"+enlaces(r)}
cargar();
</script></body></html>
"""

if __name__ == "__main__":
    main()
