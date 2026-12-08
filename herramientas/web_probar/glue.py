"""Puente entre la pagina /probar/ y el programa abogadomateocano (corre en el navegador, sin servidor)."""
import io, json, re, zipfile
from abogadomateocano import plazos, utilidades, validar, contratos, anonimizar


def plazo(fecha, dias):
    try:
        t = plazos.informe(plazos.leer_fecha(fecha), int(dias))
    except Exception:
        return json.dumps({"error": "Revisá la fecha (DD/MM/AAAA) y los días."})
    t = "\n".join(l for l in t.splitlines() if not l.startswith("Quedan"))
    return json.dumps({"texto": t})


def dato(valor):
    partes = [x for x in valor.split() if x.strip()]
    return json.dumps({"lineas": [utilidades.controlar_dato(x) for x in partes][:20]})


def revisar(texto, tipo):
    out = {"alertas": validar.revisar_texto(texto)}
    if tipo:
        try:
            out["contrato"] = contratos.revisar_contrato(texto, tipo)
        except KeyError:
            pass
    return json.dumps(out)


def tapar(texto):
    return json.dumps({"texto": anonimizar.tapar_texto(texto)[0]})


def tipos():
    return {k: v.get("nombre", k) for k, v in contratos.cargar().get("tipos", {}).items()}


def docx_texto(datos):
    z = zipfile.ZipFile(io.BytesIO(bytes(datos)))
    xml = z.read("word/document.xml").decode("utf-8", "ignore")
    xml = re.sub(r"</w:p>", "\n", xml)
    xml = re.sub(r"<w:tab/>", " ", xml)
    txt = re.sub(r"<[^>]+>", "", xml)
    return txt.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&apos;", "'")
