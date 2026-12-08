"""Leer el texto de PDF, Word, imágenes y txt.

Si un PDF no tiene texto (escaneado), se pasa por OCR con Tesseract cuando
está instalado. Cada página queda identificada para poder decir de dónde
salió cada dato.
"""

import os


class Pagina:
    def __init__(self, archivo, numero, texto, ocr=False):
        self.archivo = archivo
        self.numero = numero
        self.texto = texto or ""
        self.ocr = ocr

    @property
    def origen(self):
        nombre = os.path.basename(self.archivo)
        extra = " (OCR)" if self.ocr else ""
        return f"{nombre}, pág. {self.numero}{extra}"


def _ocr_imagen(imagen):
    try:
        import pytesseract
    except ImportError:
        return ""
    try:
        return pytesseract.image_to_string(imagen, lang="spa")
    except Exception:
        try:
            return pytesseract.image_to_string(imagen)
        except Exception:
            return ""


def _leer_pdf(ruta, usar_ocr=True):
    paginas = []
    try:
        import pdfplumber
        with pdfplumber.open(ruta) as pdf:
            for i, pag in enumerate(pdf.pages, 1):
                texto = pag.extract_text() or ""
                ocr = False
                if len(texto.strip()) < 20 and usar_ocr:
                    try:
                        imagen = pag.to_image(resolution=300).original
                        texto = _ocr_imagen(imagen)
                        ocr = True
                    except Exception:
                        pass
                paginas.append(Pagina(ruta, i, texto, ocr))
        return paginas
    except ImportError:
        pass
    from pypdf import PdfReader
    for i, pag in enumerate(PdfReader(ruta).pages, 1):
        paginas.append(Pagina(ruta, i, pag.extract_text() or ""))
    return paginas


def _leer_docx(ruta):
    import docx
    doc = docx.Document(ruta)
    partes = [p.text for p in doc.paragraphs]
    for tabla in doc.tables:
        for fila in tabla.rows:
            partes.append(" | ".join(c.text for c in fila.cells))
    return [Pagina(ruta, 1, "\n".join(partes))]


def leer(ruta, usar_ocr=True):
    """Devuelve la lista de páginas de un archivo."""
    ext = os.path.splitext(ruta)[1].lower()
    if ext == ".pdf":
        return _leer_pdf(ruta, usar_ocr)
    if ext == ".docx":
        return _leer_docx(ruta)
    if ext in (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"):
        from PIL import Image
        return [Pagina(ruta, 1, _ocr_imagen(Image.open(ruta)), ocr=True)]
    with open(ruta, encoding="utf-8", errors="ignore") as f:
        return [Pagina(ruta, 1, f.read())]


def leer_varios(rutas, usar_ocr=True):
    paginas = []
    for ruta in rutas:
        paginas.extend(leer(ruta, usar_ocr))
    return paginas
