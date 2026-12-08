"""0.9.0: contratos entre privados (RR.HH., pymes, comercio exterior) y PDF a Word."""
import os

import docx
import pytest

from abogadomateocano import contratos, utilidades


def test_tipos_privados_estan_en_la_lista():
    tipos = contratos.cargar()["tipos"]
    for k in ("rrhh_contrato_trabajo", "rrhh_sancion", "rrhh_despido_causa", "pyme_proveedor",
              "pyme_confidencialidad", "intl_compraventa", "locacion_servicios"):
        assert k in tipos


def test_privado_no_pide_cosas_del_estado():
    r = contratos.revisar_contrato("Contrato entre partes. Objeto: servicios. CUIT 30-71234567-2.", "pyme_proveedor")
    todo = " ".join(r["faltan"] + r["documentos"])
    assert "partida" not in todo.lower() and "imputaci" not in todo.lower() and "afectaci" not in todo.lower()
    assert "Entregables" in todo


def test_sancion_sin_hechos_y_con_descuento():
    texto = "Se suspende al empleado por mala conducta. Se descontará del sueldo el día."
    r = contratos.revisar_contrato(texto, "rrhh_sancion")
    alertas = " ".join(r["alertas_rojas"])
    assert "hechos concretos" in alertas and "Descuento de sueldo" in alertas


def test_despido_con_motivo_generico():
    r = contratos.revisar_contrato("Por pérdida de confianza se extingue el contrato.", "rrhh_despido_causa")
    assert any("genéricos" in a for a in r["alertas_rojas"])


def test_contrato_del_estado_sigue_igual():
    r = contratos.revisar_contrato("Objeto. Precio a convenir.", "general")
    assert any("Imputación" in x for x in r["faltan"])


def test_pdf_a_word_con_texto(tmp_path):
    from reportlab.pdfgen import canvas
    pdf = tmp_path / "caso.pdf"
    c = canvas.Canvas(str(pdf))
    c.drawString(72, 750, "Contrato de locacion de servicios entre las partes del caso de prueba.")
    c.showPage()
    c.drawString(72, 750, "Segunda pagina con otro texto suficientemente largo para leerse.")
    c.save()
    d, n, o, v = utilidades.pdf_a_word(str(pdf), str(tmp_path), ocr=False)
    assert n == 2 and o == 0 and v == []
    assert os.path.basename(d) == "caso (editable).docx"
    textos = " ".join(p.text for p in docx.Document(d).paragraphs)
    assert "locacion de servicios" in textos and "Segunda pagina" in textos
