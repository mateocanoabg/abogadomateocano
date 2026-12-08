from abogadomateocano import guia, vigencia


def test_vigencia_marca_derogadas_y_respeta_articulos():
    t = "Reclamo la multa de la Ley 25.323 y el art. 80 LCT. También cito la Ley 24.013, art. 120 y la Ley 26.994."
    avisos = vigencia.revisar(t)
    citas = [a["cita"] for a in avisos]
    assert "Ley 25.323" in citas
    assert any(a["cita"] == "LCT" and a["nivel"] == "rojo" for a in avisos)
    assert not any("26.994" in c for c in citas)


def test_vigencia_articulo_fuera_de_rango_no_avisa():
    assert vigencia.revisar("Ley 24.013, art. 2") == []


def test_vigencia_informe_sin_avisos_aclara_limite():
    assert "no prueba" in vigencia.informe([], 3)


def test_guia_busca_y_muestra_fuente():
    r = guia.informe("juzgado trabajo")
    assert "Fuente:" in r and "Trabajo" in r
    assert "No encontré" in guia.informe("zzzz qqqq")
