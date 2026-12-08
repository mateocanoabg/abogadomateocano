"""0.10.0: funciones para juzgados (despacho, proveido, paradas, tiempos)."""
import datetime as dt

import docx
import pytest

from abogadomateocano import cli, juzgado

HOY = dt.date(2026, 12, 8)


def test_modelo_con_huecos_y_autor(tmp_path):
    ruta, faltan = juzgado.modelo("traslado", {"parte": "la actora", "plazo": "5"}, str(tmp_path / "t.docx"))
    d = docx.Document(ruta)
    texto = "\n".join(p.text for p in d.paragraphs)
    assert "5 días" in texto and "[COMPLETAR: que se traslada]" in texto
    assert "que_se_traslada" in faltan and "como_se_notifica" in faltan
    assert d.core_properties.author == "Dr. Mateo Cano"


def test_modelos_no_citan_normas():
    for k, m in juzgado.MODELOS.items():
        todo = " ".join(m["cuerpo"])
        assert not juzgado.NORMA.search(todo), k


def test_modelo_desconocido():
    with pytest.raises(ValueError):
        juzgado.modelo("nada", {}, "x.docx")


def test_palabra_a_numero():
    assert juzgado.palabra_a_numero("cinco") == 5
    assert juzgado.palabra_a_numero("treinta y cinco") == 35
    assert juzgado.palabra_a_numero("Quince") == 15
    assert juzgado.palabra_a_numero("xx") is None


PROVEIDO_BUENO = ("San Fernando, 03/12/2026. Córrase traslado de la demanda a la parte demandada por el plazo de cinco (5) "
                  "días. Notifíquese por cédula. Fdo. Juez.")


def test_proveido_limpio():
    assert juzgado.controlar_proveido(PROVEIDO_BUENO, hoy=HOY) == []


def test_proveido_sin_fecha_ni_plazo():
    h = juzgado.controlar_proveido("Córrase traslado a la actora. Notifíquese. Fdo. Juez.", hoy=HOY)
    t = " ".join(x[1] for x in h)
    assert "No tiene fecha" in t and "no dice el plazo" in t


def test_proveido_letras_y_numeros():
    h = juzgado.controlar_proveido(PROVEIDO_BUENO.replace("cinco (5)", "cinco (3)"), hoy=HOY)
    assert any("en letras" in x[1] for x in h)


def test_proveido_audiencia_en_sabado_y_fecha_anterior():
    txt = ("San Fernando, 03/12/2026. Fíjase audiencia para el 12/12/2026 a las 10 horas. Notifíquese. Fdo. Juez. "
           "Se tiene presente el escrito del 01/12/2026.")
    t = " ".join(x[1] for x in juzgado.controlar_proveido(txt, hoy=HOY))
    assert "sábado" in t and "anterior a la del proveído" in t


def test_proveido_intima_sin_apercibimiento_y_norma():
    txt = "Catamarca, 03/12/2026. Intímase a la actora a presentar el poder en 3 días conforme art. 47. Notifíquese. Dra. X"
    t = " ".join(x[1] for x in juzgado.controlar_proveido(txt, hoy=HOY))
    assert "apercibimiento" in t and "A VERIFICAR" in t


def test_proveido_futuro_y_hueco():
    t = " ".join(x[1] for x in juzgado.controlar_proveido(
        "Catamarca, 20/12/2026. Téngase presente [COMPLETAR: qué]. Fdo. Juez.", hoy=HOY))
    assert "posterior a hoy" in t and "hueco" in t


def test_proveido_desde_docx(tmp_path):
    d = docx.Document()
    d.add_paragraph(PROVEIDO_BUENO)
    d.save(tmp_path / "p.docx")
    assert juzgado.controlar_proveido(str(tmp_path / "p.docx"), hoy=HOY) == []


FILAS = [
    {"causa": "A", "juzgado": "J1", "tipo": "desalojo", "ultimo_movimiento": "01/09/2026"},
    {"causa": "B", "juzgado": "J1", "tipo": "desalojo", "ultimo_movimiento": "20/11/2026"},
    {"causa": "C", "juzgado": "J2", "tipo": "cobro", "ultimo_movimiento": "05/12/2026"},
    {"causa": "D", "juzgado": "J2", "tipo": "cobro", "ultimo_movimiento": ""},
    {"causa": "E", "juzgado": "J2", "tipo": "cobro", "ultimo_movimiento": "01/01/2027"},
    {"causa": "F", "juzgado": "J2", "tipo": "cobro", "ultimo_movimiento": "01/04/2026"},
]


def test_paradas_tramos_y_agenda(tmp_path):
    res = juzgado.causas_paradas(FILAS, hoy=HOY, desde_dias=30)
    assert [i["causa"] for i in res["tramos"][180]] == ["F"]
    assert [i["causa"] for i in res["tramos"][90]] == ["A"]
    assert res["tramos"][30] == [] and res["tramos"][60] == []
    assert {i["causa"] for i in res["sin_datos"]} == {"D", "E"}
    assert res["total"] == 6
    volver = res["tramos"][90][0]["volver_a_mirar"]
    assert volver > HOY and volver.weekday() < 5
    txt = juzgado.informe_paradas(res, HOY)
    assert "2 de 6" in txt and "FALTAN DATOS" in txt
    csv_ = juzgado.guardar_agenda_csv(res, str(tmp_path / "a.csv"))
    assert open(csv_, encoding="utf-8-sig").read().count("\n") == 3


TIEMPOS = ([{"tipo": "desalojo", "ingreso": f"01/0{m}/2026", "sentencia": f"01/0{m + 1}/2026", "causa": f"Perez{m}"}
            for m in range(1, 7)]
           + [{"tipo": "cobro", "ingreso": "01/01/2026", "sentencia": "11/01/2026", "causa": "Gomez"}]
           + [{"tipo": "desalojo", "ingreso": "05/05/2026", "sentencia": "01/05/2026", "causa": "x"},
              {"tipo": "desalojo", "ingreso": "", "sentencia": "01/05/2026", "causa": "y"}])


def test_tiempos_mediana_minimo_y_descartes(tmp_path):
    res = juzgado.tiempos(TIEMPOS, "ingreso", "sentencia", "tipo", minimo=5)
    d = {f["grupo"]: f for f in res["filas"]}
    assert d["desalojo"]["casos"] == 6 and 29 <= d["desalojo"]["mediana"] <= 31
    assert "mediana" not in d["cobro"] and d["cobro"]["casos"] == 1
    assert res["descartados"] == {"sin_fecha": 1, "negativos": 1}
    txt = juzgado.informe_tiempos(res, HOY)
    assert "6 casos" in txt and "sin cifras" in txt and "Perez" not in txt
    ruta = juzgado.guardar_tiempos_csv(res, str(tmp_path / "t.csv"), HOY)
    contenido = open(ruta, encoding="utf-8-sig").read()
    assert "Perez" not in contenido and "desalojo;6" in contenido


def test_tiempos_rechaza_columna_de_nombres():
    filas = [{"a": "01/01/2026", "b": "02/01/2026", "parte": f"Persona {i}"} for i in range(40)]
    with pytest.raises(ValueError, match="valores distintos"):
        juzgado.tiempos(filas, "a", "b", "parte")


def test_tiempos_columna_inexistente():
    with pytest.raises(ValueError):
        juzgado.tiempos([{"a": "01/01/2026"}], "a", "z")


def test_cli_despacho_y_proveido(tmp_path, capsys):
    assert cli.main(["despacho"]) == 0
    assert "traslado" in capsys.readouterr().out
    out = str(tmp_path / "d.docx")
    assert cli.main(["despacho", "vista", "--dato", "parte=la actora", "--salida", out]) == 0
    assert "huecos" in capsys.readouterr().out
    arch = tmp_path / "p.txt"
    arch.write_text(PROVEIDO_BUENO, encoding="utf-8")
    assert cli.main(["proveido", str(arch), "--hoy", "08/12/2026"]) == 0
    assert "PUEDE FIRMARSE" in capsys.readouterr().out


def test_cli_paradas_y_tiempos(tmp_path, capsys):
    p = tmp_path / "c.csv"
    p.write_text("causa,juzgado,ultimo_movimiento,tipo\nA,J1,01/09/2026,desalojo\n", encoding="utf-8")
    assert cli.main(["paradas", str(p), "--hoy", "08/12/2026"]) == 0
    assert "90 A 179" in capsys.readouterr().out
    q = tmp_path / "t.csv"
    q.write_text("tipo,ingreso,sentencia\nx,01/01/2026,31/01/2026\n", encoding="utf-8")
    assert cli.main(["tiempos", str(q), "--desde", "ingreso", "--hasta", "sentencia", "--por", "tipo"]) == 0
    assert cli.main(["tiempos", str(q), "--desde", "ingreso", "--hasta", "nada"]) == 1
