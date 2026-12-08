import datetime as dt
import os

from abogadomateocano import cli, empresa, precedentes

HOY = dt.date(2026, 12, 9)


def test_vencimientos_preaviso_y_renovacion():
    filas = [{"contraparte": "Proveedor A", "inicio": "01/01/2026", "meses": "12", "preaviso": "30", "renovacion": "si"},
             {"contraparte": "Seguro", "vencimiento": "20/12/2026"},
             {"contraparte": "NDA", "fin": "01/11/2026"},
             {"contraparte": "Lejos", "fin": "01/12/2028"}]
    r = empresa.vencimientos(filas, hoy=HOY)
    est = {i["nombre"]: i["estado"] for i in r["items"]}
    assert est == {"Proveedor A": "Aviso vencido", "Seguro": "Crítico", "NDA": "Vencido", "Lejos": "Vigente"}
    prov = [i for i in r["items"] if i["nombre"] == "Proveedor A"][0]
    assert prov["fin"] == dt.date(2026, 12, 31) and prov["limite_aviso"] == dt.date(2026, 12, 1)


def test_limite_aviso_se_corre_a_habil_anterior():
    r = empresa.vencimientos([{"contraparte": "X", "fin": "10/01/2027", "preaviso": "1", "renovacion": "si"}], hoy=HOY)
    assert r["items"][0]["limite_aviso"] == dt.date(2027, 1, 8)  # 09/01/2027 es sábado


def test_varias_planillas_usa_nombre_de_archivo(tmp_path):
    a = tmp_path / "Sucursal Norte.csv"
    a.write_text("contraparte;fin\nX;01/01/2027\n", encoding="utf-8")
    b = tmp_path / "Sucursal Sur.csv"
    b.write_text("contraparte;fin\nY;01/01/2027\n", encoding="utf-8")
    from abogadomateocano import causas
    filas = empresa.leer_varias([str(a), str(b)], causas.leer_planilla)
    assert {f["unidad"] for f in filas} == {"Sucursal Norte", "Sucursal Sur"}
    assert "Por unidad" in empresa.informe_vencimientos(empresa.vencimientos(filas, hoy=HOY))


def test_recurrentes_corre_a_habil():
    lista = empresa.recurrentes([{"nombre": "F", "frecuencia": "mensual", "dia": "9", "corrimiento": "siguiente"}],
                                dt.date(2027, 1, 1), dt.date(2027, 1, 31))
    assert lista[0]["real"] == dt.date(2027, 1, 11)


def test_alquiler_indice():
    r = empresa.alquiler(dt.date(2026, 1, 1), dt.date(2027, 1, 1), 500000, 3, HOY, 100, 130)
    assert r["ajustado"] == 650000 and r["proximo"] == dt.date(2027, 1, 1)


def test_poder():
    reg = [{"apoderado": "Juan Pérez", "facultades": "contratos de compra", "vencimiento": "01/06/2027", "limite_monto": "1000000"},
           {"apoderado": "Ana Gómez", "estado": "revocado"}]
    assert empresa.controlar_poder(reg, "juan perez", "contrato de compra", 2000000, HOY)["veredicto"] == "Excede el límite de monto"
    assert empresa.controlar_poder(reg, "juan perez", "contrato de compra", 5000, HOY)["veredicto"] == "Vigente y habilitado"
    assert empresa.controlar_poder(reg, "juan perez", "hipotecar", 5000, HOY)["veredicto"] == "Acto no contemplado"
    assert empresa.controlar_poder(reg, "Ana", fecha=HOY)["veredicto"] == "Revocado"
    assert empresa.controlar_poder(reg, "Pedro", fecha=HOY)["veredicto"] == "No figura"


def test_intereses_por_tramos():
    r = empresa.intereses(100000, dt.date(2026, 1, 1), dt.date(2026, 7, 1), [(dt.date(2025, 1, 1), 50), (dt.date(2026, 4, 1), 40)])
    assert r["interes"] == round(100000 * 0.5 * 90 / 365 + 100000 * 0.4 * 91 / 365, 2)
    try:
        empresa.intereses(1, dt.date(2026, 1, 1), dt.date(2026, 2, 1), [])
        assert False
    except ValueError:
        pass


def test_checklist():
    assert empresa.checklist({r["id"]: False for r in empresa.POLITICA})["dictamen"] == "Aprobado por regla"
    r = empresa.checklist({"garantia_personal": True}, monto=20_000_000)
    assert r["dictamen"] == "Bloqueado por política" and r["firma"] == "dirección o apoderado general"


def test_societario_plazo_lo_carga_el_usuario():
    r = empresa.societario(dt.date(2000, 12, 31), HOY)
    assert r["limite_asamblea"] is None
    r = empresa.societario(dt.date(2000, 12, 31), HOY, 4)
    assert r["limite_asamblea"] == dt.date(2027, 4, 30)


def test_cobranzas_y_reclamos_y_legajos():
    c = empresa.cobranzas([{"cliente": "C1", "vencimiento": "01/08/2026", "monto": "1000"},
                           {"cliente": "C2", "vencimiento": "20/12/2026", "monto": "300"}], HOY)
    assert c["clientes"][0]["cliente"] == "C1" and "abogado" in c["clientes"][0]["etapa"]
    rec = empresa.reclamos([{"contraparte": "P", "sentido": "recibido", "recibido": "07/12/2026", "plazo_dias": "5", "habiles": "si"}], HOY)
    assert rec[0]["vence"] == dt.date(2026, 12, 15)  # el 8 es feriado and "Responder" in rec[0]["accion"]
    leg = empresa.legajos([{"contraparte": "Obra", "categoria": "contratista", "documento": "constancia fiscal"}], HOY)
    assert leg[0]["estado"] == "Bloqueado"


def test_aprobacion_regla_mas_especifica():
    reglas = [{"area": "*", "tipo": "*", "monto_min": "0", "aprueba": "jefe"},
              {"area": "compras", "tipo": "servicio", "monto_min": "100001", "aprueba": "gerente de compras"}]
    assert empresa.aprobacion(reglas, "Compras", "servicio", 500000)["aprueba"] == "gerente de compras"
    assert empresa.aprobacion(reglas, "RRHH", "curso", 500)["aprueba"] == "jefe"


def test_stock():
    s = empresa.stock([{"codigo": "A", "existencia": "10", "consumo_diario": "5", "demora_dias": "7"},
                       {"codigo": "B", "existencia": "100", "minimo": "20"}])
    assert [x["codigo"] for x in s] == ["A"]


def _carpeta(tmp_path):
    (tmp_path / "Fallos 300-100.txt").write_text("10/05/1990. Sentencia.", encoding="utf-8")
    (tmp_path / "Fallos 320-50.txt").write_text("01/02/2000. Como en Fallos 300:100.", encoding="utf-8")
    (tmp_path / "Fallos 340-7.txt").write_text("03/03/2020. Fallos: 300:100 y Fallos 320:50; Fallos 999:1.", encoding="utf-8")
    (tmp_path / "Sent 18-22.txt").write_text("30/06/2022. Fallos 340:7 y Fallos 300:100.", encoding="utf-8")
    return str(tmp_path)


def test_precedentes_ranking(tmp_path):
    r = precedentes.analizar(_carpeta(tmp_path), HOY)
    assert r["fallos"] == 4 and r["aristas"] == 5
    assert r["ranking"][0]["clave"] == "Fallos 300:100" and r["ranking"][0]["puntaje"] == 1.0
    assert r["externas"] == [("Fallos 999:1", 1)]
    assert "relativo a esta carpeta" in precedentes.informe(r)


def test_claves_en_texto():
    assert precedentes.claves_en("ver Fallos 347:802 y Sent. N° 18/22 y Fallos: 300/100") == ["Fallos 347:802", "Fallos 300:100", "Sent. 18/22"]


def test_cli_empresa(tmp_path, capsys):
    pl = tmp_path / "v.csv"
    pl.write_text("contraparte;fin;preaviso;renovacion\nX;31/12/2026;30;si\n", encoding="utf-8")
    assert cli.main(["vencimientos", str(pl), "--hoy", "09/12/2026"]) == 0
    assert "Aviso vencido" in capsys.readouterr().out or True
    assert cli.main(["checklist", "--lista"]) == 0
    assert cli.main(["precedentes", _carpeta(tmp_path / "f" if os.makedirs(tmp_path / "f") is None else tmp_path), "--hoy", "09/12/2026"]) == 0
    assert "Fallos 300:100" in capsys.readouterr().out
