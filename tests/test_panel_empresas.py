import io
import threading
from http.server import ThreadingHTTPServer

from abogadomateocano import empresa, panel


def _servidor():
    s = ThreadingHTTPServer(("127.0.0.1", 0), panel.Manejador if hasattr(panel, "Manejador") else panel.H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


def test_planilla_ejemplo_se_lee_y_da_semaforo():
    import csv
    filas = [{k.strip().lower(): v for k, v in r.items()} for r in csv.DictReader(io.StringIO(empresa.PLANILLA_EJEMPLO))]
    import datetime as dt
    res = empresa.vencimientos(filas, hoy=dt.date(2026, 12, 8))
    estados = {i["estado"] for i in res["items"]}
    assert "Aviso vencido" in estados and "Crítico" in estados
    assert "AVISO VENCIDO" in empresa.informe_vencimientos(res)


def test_panel_tiene_seccion_empresas():
    src = open(panel.__file__, encoding="utf-8").read()
    assert 'id="empresas"' in src and "/api/vencimientos" in src


def test_tabla_societaria_carga_y_marca_estado():
    import os
    import yaml
    ruta = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recetas", "tabla_societaria.yaml")
    with open(ruta, encoding="utf-8") as f:
        d = yaml.safe_load(f)
    assert set(d) == {"sociedad_anonima", "sociedad_de_responsabilidad_limitada", "sociedad_por_acciones_simplificada"}
    for filas in d.values():
        for x in filas:
            assert x["estado"] in ("verificado", "verificar") and x["norma"]


def test_tabla_prescripcion_marca_estado():
    import os
    import yaml
    ruta = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "recetas", "tabla_prescripcion.yaml")
    with open(ruta, encoding="utf-8") as f:
        d = yaml.safe_load(f)
    assert d["reclamo_general"]["plazo"] == "5 años" and d["reclamo_general"]["estado"] == "verificado"
    for clave in ("dos_años", "un_año", "discutido_o_sin_leer", "reglas_generales"):
        for x in d[clave]:
            assert x["estado"] in ("verificado", "verificar") and x["norma"]
