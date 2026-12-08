"""Puente entre la pagina /probar/ y el programa abogadomateocano (corre en el navegador, sin servidor)."""
import io, json, re, zipfile
from abogadomateocano import chat, contratos


def plazo(fecha, dias):
    return json.dumps(chat.plazo(fecha, dias))


def dato(valor):
    return json.dumps(chat.dato(valor))


def revisar(texto, tipo):
    return json.dumps(chat.revisar(texto, tipo))


def tapar(texto):
    return json.dumps(chat.tapar(texto))


def tipos():
    return {k: v.get("nombre", k) for k, v in contratos.cargar().get("tipos", {}).items()}


def docx_texto(datos):
    z = zipfile.ZipFile(io.BytesIO(bytes(datos)))
    xml = z.read("word/document.xml").decode("utf-8", "ignore")
    xml = re.sub(r"</w:p>", "\n", xml)
    xml = re.sub(r"<w:tab/>", " ", xml)
    txt = re.sub(r"<[^>]+>", "", xml)
    return txt.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&apos;", "'")
