import datetime as dt

from abogadomateocano import pyme


def test_prescripcion_cheque_un_anio_y_estados():
    cat = pyme.catalogo()
    n = next(i for i, c in enumerate(cat, 1) if "cheque" in c["tema"])
    r = pyme.prescripcion(n, dt.date(2025, 3, 1), hoy=dt.date(2026, 12, 8), cat=cat)
    assert r["vence"] == dt.date(2026, 3, 1) and r["estado"] == "posiblemente prescripta"
    txt = pyme.informe_prescripcion(r)
    assert "2541" in txt and "Orientativo" in txt
    r2 = pyme.prescripcion(n, dt.date(2026, 1, 15), hoy=dt.date(2026, 12, 8), cat=cat)
    assert r2["estado"] == "próxima a vencer"
    assert "1." in pyme.lista_creditos(cat)


def test_prescripcion_fuera_de_rango():
    try:
        pyme.prescripcion(999, dt.date(2025, 1, 1))
    except ValueError as e:
        assert "Elegí" in str(e)
    else:
        raise AssertionError


def test_clausulas_detecta_y_avisa_si_no_hay():
    t = "El contrato se renovará automáticamente por igual período. Las partes se someten a los tribunales ordinarios de la Ciudad de Buenos Aires. El proveedor no será responsable por daños indirectos."
    nombres = [h["nombre"] for h in pyme.clausulas(t)]
    assert "Renovación automática" in nombres and "Jurisdicción en otro lugar" in nombres and "Límite o exclusión de responsabilidad" in nombres
    assert "No encontré" in pyme.informe_clausulas(pyme.clausulas("Precio fijo de cien pesos."))


def test_cobro_niveles():
    assert pyme.cobro(["cheque"])["nivel"] == "fuerte"
    assert "art. 25" in pyme.informe_cobro(pyme.cobro(["cheque"]))
    assert pyme.cobro(["factura", "remito", "orden"])["nivel"] == "media"
    assert pyme.cobro(["factura"])["nivel"] == "débil"
    assert pyme.cobro(["factura", "remito"])["nivel"] == "media"


def test_prescripcion_discutida_no_calcula_fecha():
    cat = pyme.catalogo()
    n = next(i for i, c in enumerate(cat, 1) if "facturas" in c["tema"])
    assert pyme.prescripcion(n, dt.date(2025, 1, 1), cat=cat)["vence"] is None
    seg = next(c for c in cat if c["tema"] == "seguros")
    assert seg["discutido"]


def test_carta_recibida_horas_y_dias():
    r = pyme.respuesta_cd(dt.date(2026, 12, 4), "48 horas")
    assert r["corrido"] == dt.date(2026, 12, 6) and r["habil"] > r["corrido"]
    r2 = pyme.respuesta_cd(dt.date(2026, 12, 4), "10 días hábiles")
    assert "habil" in r2 and "corrido" not in r2
    assert "No contestes" in pyme.informe_respuesta_cd(r2)


def test_datos_personales():
    r = pyme.datos_personales({"salud": True, "exterior": False})
    assert r["nivel"] == "alto" and len(r["faltan"]) == 4
    assert "art. 7" in pyme.informe_datos_personales(r)


def test_chat_del_panel_usa_las_herramientas():
    from abogadomateocano import chat
    lista = chat.prescripcion_lista()
    assert any(x["corto"] == "Cheque" and x["comun"] for x in lista)
    n = next(x["n"] for x in lista if x["corto"] == "Cheque")
    assert chat.prescripcion(n, "01/03/2025")["vence"] == "01/03/2026"
    assert chat.carta("04/12/2026", "48 horas")["limite"] == "06/12/2026"
    assert chat.cobro("cheque")["nivel"] == "fuerte"
    assert chat.clausulas("Exclusividad total")["n"] == 1
    assert "error" in chat.prescripcion(999, "01/01/2025")
