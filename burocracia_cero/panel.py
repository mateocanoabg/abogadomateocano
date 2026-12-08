"""Panel web local: la app para usar todo desde el navegador.

python -m burocracia_cero panel     abre http://127.0.0.1:8765/

Solo atiende pedidos de la propia PC (127.0.0.1). Los pedidos que hacen algo son
POST con un encabezado propio, así una página de otro sitio no puede mandarlos.
Los archivos subidos y los documentos armados quedan en TuUsuario/BurocraciaCero/trabajos.
Solo librería estándar. Basado en el panel local del Hub Jurídico del mismo autor.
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
from urllib.parse import unquote

from . import AUTOR, CONTACTO, __version__, armar, bitacora, contratos, extraer, ia, pases, validar
from .recetas import NO_RECETAS, Receta

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TRABAJOS = os.path.join(os.path.expanduser("~"), "BurocraciaCero", "trabajos")
HOSTS_OK = {"127.0.0.1", "localhost", "[::1]"}
MAX_SUBIDA = 80 * 1024 * 1024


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
    ruta = os.path.abspath(os.path.join(RAIZ, rid))
    if not ruta.startswith(RAIZ + os.sep) or not ruta.endswith(".yaml"):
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
    server_version = "BurocraciaCero"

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
        largo = int(self.headers.get("Content-Length") or 0)
        if largo > MAX_SUBIDA:
            raise ValueError("Archivo demasiado grande")
        return self.rfile.read(largo)

    def _formulario(self):
        """Devuelve (campos, archivos) de un POST multipart."""
        crudo = self._leer()
        tipo = self.headers.get("Content-Type", "")
        if "multipart/form-data" not in tipo:
            return json.loads(crudo or b"{}"), []
        msg = BytesParser(policy=politica).parsebytes(
            b"Content-Type: " + tipo.encode() + b"\r\n\r\n" + crudo)
        campos, archivos = {}, []
        for parte in msg.iter_parts():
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
        if self.path == "/":
            cuerpo = PAGINA.replace("{{VERSION}}", __version__).replace("{{AUTOR}}", AUTOR) \
                .replace("{{CONTACTO}}", CONTACTO).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Security-Policy", "default-src 'self' 'unsafe-inline'")
            self.end_headers()
            return self.wfile.write(cuerpo)
        if self.path == "/api/estado":
            conf = ia.config()
            return self._json({
                "recetas": _recetas(),
                "contratos": {k: v.get("nombre", k) for k, v in contratos.cargar().get("tipos", {}).items()},
                "pases": {k: v.get("descripcion", "") for k, v in pases.cargar().items()},
                "ia": {"proveedor": conf["proveedor"], "modelo": conf["modelo"], "activa": ia.activa(),
                       "anonimiza": conf["anonimizar"]},
                "bandeja": bitacora.informe(),
            })
        m = re.fullmatch(r"/descargar/([0-9a-f]{12})/(.+)", self.path)
        if m:
            nombre = _nombre_seguro(unquote(m.group(2)))
            ruta = os.path.join(TRABAJOS, m.group(1), "salida", nombre)
            if not os.path.isfile(ruta):
                return self.send_error(404)
            with open(ruta, "rb") as f:
                datos = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{m.group(2)}")
            self.send_header("Content-Length", str(len(datos)))
            self.end_headers()
            return self.wfile.write(datos)
        self.send_error(404)

    def do_POST(self):
        if not self._host_ok() or self.headers.get("X-BC") != "1":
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
            if self.path == "/api/resumir":
                texto = "\n".join(p.texto for p in extraer.leer_varios(rutas))
                return self._json({"resumen": ia.resumir_expediente(texto)})
            if self.path == "/api/bandeja":
                res = bitacora.registrar_bandeja(campos.get("texto", ""))
                res["informe"] = bitacora.informe(dias_alerta=int(campos.get("dias") or 5))
                return self._json(res)
            if self.path == "/api/pase":
                return self._json({"texto": pases.armar_pase(campos["clave"], campos.get("datos") or {})})
            self.send_error(404)
        except Exception as e:  # el error se muestra en pantalla
            self._json({"error": str(e)}, 400)


def servir(puerto=8765, abrir=True):
    os.makedirs(TRABAJOS, exist_ok=True)
    srv = ThreadingHTTPServer(("127.0.0.1", puerto), Manejador)
    url = f"http://127.0.0.1:{puerto}/"
    print(f"Burocracia Cero, creado por el {AUTOR}. Panel en {url}  (cerrá esta ventana para apagarlo)")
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
<title>Burocracia Cero</title>
<style>
:root{--azul:#1f3a5f;--claro:#eef3f8;--rojo:#b3261e;--verde:#1e7b34}
*{box-sizing:border-box}body{margin:0;font-family:Segoe UI,Arial,sans-serif;background:#f6f7f9;color:#1d1d1f}
header{background:var(--azul);color:#fff;text-align:center;padding:22px 10px}
header h1{margin:0;font-size:34px;letter-spacing:2px}header p{margin:6px 0 0;font-size:17px;opacity:.9}
nav{display:flex;flex-wrap:wrap;gap:4px;justify-content:center;background:#fff;padding:8px;border-bottom:1px solid #ddd}
nav button{border:0;background:var(--claro);padding:10px 16px;border-radius:8px;cursor:pointer;font-size:15px}
nav button.activo{background:var(--azul);color:#fff}
main{max-width:980px;margin:18px auto;padding:0 12px}section{display:none;background:#fff;border-radius:12px;padding:18px;box-shadow:0 1px 3px #0001}
section.activo{display:block}label{display:block;font-weight:600;margin:12px 0 4px}
select,input,textarea{width:100%;padding:9px;border:1px solid #ccd;border-radius:8px;font-size:15px}
textarea{min-height:140px;font-family:Consolas,monospace}
.btn{background:var(--azul);color:#fff;border:0;padding:12px 20px;border-radius:8px;font-size:16px;cursor:pointer;margin-top:14px}
.alerta{color:var(--rojo)}.ok{color:var(--verde)}pre{white-space:pre-wrap;background:#f3f4f6;padding:12px;border-radius:8px}
table{width:100%;border-collapse:collapse}td{border-bottom:1px solid #eee;padding:6px;vertical-align:top}td input{padding:6px}
.origen{font-size:12px;color:#666}footer{text-align:center;color:#666;font-size:13px;margin:24px}
</style></head><body>
<header><h1>BUROCRACIA CERO</h1><p>Creado por el {{AUTOR}} &middot; {{CONTACTO}}</p></header>
<nav id="nav"></nav>
<main>
<section id="armar"><h2>Armar documentos</h2>
<label>1. Qué querés armar</label><select id="receta"></select><p id="desc" class="origen"></p>
<label>2. Archivos del expediente (PDF, Word o fotos)</label><input type="file" id="arch_armar" multiple>
<button class="btn" onclick="armarDocs()">3. Armar</button>
<div id="res_armar"></div></section>

<section id="revisar"><h2>Revisar un contrato o documento</h2>
<label>Tipo de contrato (dejalo vacío si no es un contrato)</label><select id="tipo"></select>
<label>Archivo</label><input type="file" id="arch_revisar" multiple>
<button class="btn" onclick="revisar()">Revisar</button><div id="res_revisar"></div></section>

<section id="bandeja"><h2>Bitácora de bandeja</h2>
<p>En el Escritorio Único: Ctrl+A y Ctrl+C sobre tus tareas. Pegalo acá:</p>
<textarea id="pegado"></textarea><label>Marcar como demorado desde (días)</label><input id="dias" type="number" value="5">
<button class="btn" onclick="bandeja()">Registrar</button><div id="res_bandeja"></div></section>

<section id="pases"><h2>Textos de pase</h2><select id="pase"></select>
<button class="btn" onclick="pase()">Armar y copiar</button><pre id="res_pase"></pre></section>

<section id="ia"><h2>Leer el expediente con IA</h2><p id="estado_ia"></p>
<label>Archivos del expediente</label><input type="file" id="arch_ia" multiple>
<button class="btn" onclick="resumir()">Resumir y buscar faltantes</button><pre id="res_ia"></pre></section>
</main>
<footer>Burocracia Cero {{VERSION}} &middot; libre y gratis para todo el Estado argentino &middot; creado por el {{AUTOR}}<br>
Ayuda a controlar, no reemplaza la lectura de quien firma.</footer>
<script>
const SEC={armar:"Armar",revisar:"Revisar contrato",bandeja:"Bandeja",pases:"Pases",ia:"IA"};let EST={},ULT=null;
const nav=document.getElementById("nav");
for(const k in SEC){const b=document.createElement("button");b.textContent=SEC[k];b.onclick=()=>ver(k);b.id="b_"+k;nav.appendChild(b)}
function ver(k){document.querySelectorAll("section").forEach(s=>s.classList.toggle("activo",s.id==k));
document.querySelectorAll("nav button").forEach(b=>b.classList.toggle("activo",b.id=="b_"+k))}
ver("armar");
function esc(t){return String(t??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]))}
async function post(url,datos){const r=await fetch(url,{method:"POST",headers:{"X-BC":"1"},body:datos});return r.json()}
function opciones(sel,obj,vacio){sel.innerHTML=(vacio?'<option value="">(no es contrato)</option>':"")+
Object.entries(obj).map(([k,v])=>`<option value="${esc(k)}">${esc(v)}</option>`).join("")}
async function cargar(){EST=await (await fetch("/api/estado")).json();
const rs={};EST.recetas.forEach(r=>rs[r.id]=r.nombre);opciones(receta,rs);receta.onchange=()=>{desc.textContent=(EST.recetas.find(r=>r.id==receta.value)||{}).descripcion||""};receta.onchange();
opciones(tipo,EST.contratos,true);opciones(pase,EST.pases);
estado_ia.innerHTML=EST.ia.activa?`IA configurada: <b>${esc(EST.ia.proveedor)}</b> (${esc(EST.ia.modelo)}). ${EST.ia.anonimiza&&EST.ia.proveedor!="local"?"Se tapan CUIT, DNI, CBU y correos antes de enviar.":""}`:
"No hay IA configurada. Copiá .env.ejemplo como .env y elegí el proveedor (puede ser una IA local gratis)."}
function archivos(id){const f=new FormData();for(const a of document.getElementById(id).files)f.append("archivos",a);return f}
async function armarDocs(datos){const f=datos?ULT.form:archivos("arch_armar");f.set("receta",receta.value);f.set("datos",JSON.stringify(datos||{}));
if(!datos)ULT={form:f};res_armar.innerHTML="Armando...";const r=await post("/api/armar",f);
if(r.error){res_armar.innerHTML=`<p class="alerta">${esc(r.error)}</p>`;return}
let h=`<h3>Documentos listos</h3>`+r.generados.map(g=>`<p><a href="/descargar/${r.trabajo}/${encodeURIComponent(g)}">${esc(g)}</a></p>`).join("");
h+=`<h3 class="${r.alertas.length?"alerta":"ok"}">Alertas: ${r.alertas.length}</h3>`+r.alertas.map(a=>`<p class="alerta">! ${esc(a)}</p>`).join("");
h+=`<h3>Datos usados (corregí y volvé a armar)</h3><table>`+Object.entries(r.valores).map(([k,v])=>
`<tr><td>${esc(k)}<div class="origen">${esc(r.origen[k]||"")}</div></td><td><input data-k="${esc(k)}" value="${esc(v)}"></td></tr>`).join("")+`</table>
<button class="btn" onclick="rearmar()">Volver a armar con estos datos</button>`;res_armar.innerHTML=h}
function rearmar(){const d={};document.querySelectorAll("#res_armar input").forEach(i=>d[i.dataset.k]=i.value);armarDocs(d)}
async function revisar(){const f=archivos("arch_revisar");f.set("tipo",tipo.value);res_revisar.innerHTML="Revisando...";const r=await post("/api/revisar",f);
if(r.error){res_revisar.innerHTML=`<p class="alerta">${esc(r.error)}</p>`;return}
res_revisar.innerHTML=r.resultados.map(x=>{let h=`<h3>${esc(x.archivo)}</h3>`;if(x.contrato){const c=x.contrato;
h+=`<p><b>Faltan (${c.faltan.length}):</b></p>`+c.faltan.map(a=>`<p class="alerta">! ${esc(a)}</p>`).join("")+
`<p><b>Preocupan (${c.alertas_rojas.length}):</b></p>`+c.alertas_rojas.map(a=>`<p class="alerta">! ${esc(a)}</p>`).join("")+
`<p><b>Documentos a pedir:</b></p>`+c.documentos.map(a=>`<p>[ ] ${esc(a)}</p>`).join("")}
return h+`<p><b>Otros controles (${x.alertas.length}):</b></p>`+x.alertas.map(a=>`<p class="alerta">! ${esc(a)}</p>`).join("")}).join("")}
async function bandeja(){const f=new FormData();f.set("texto",pegado.value);f.set("dias",dias.value);const r=await post("/api/bandeja",f);
if(r.error){res_bandeja.innerHTML=`<p class="alerta">${esc(r.error)}</p>`;return}pegado.value="";
res_bandeja.innerHTML=`<p>En bandeja: ${r.en_bandeja.length}. Entraron: ${r.entraron.length}. Salieron: ${r.salieron.length}.</p><table>`+
r.informe.map(x=>`<tr><td class="${x.demorado?"alerta":""}">${x.demorado?"DEMORADO ":""}${esc(x.expediente)}</td><td>${x.dias} días (desde ${esc(x.desde)})</td></tr>`).join("")+"</table>"}
async function pase(){const f=new FormData();f.set("clave",pase.value);const r=await post("/api/pase",f);res_pase.textContent=r.texto||r.error;
if(r.texto)navigator.clipboard?.writeText(r.texto)}
async function resumir(){res_ia.textContent="Leyendo...";const r=await post("/api/resumir",archivos("arch_ia"));res_ia.textContent=r.resumen||r.error}
cargar();
</script></body></html>
"""

if __name__ == "__main__":
    main()
