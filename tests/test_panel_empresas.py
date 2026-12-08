import io
import json
import threading
import urllib.request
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
    html = panel.PAGINA if hasattr(panel, "PAGINA") else ""
    src = open(panel.__file__, encoding="utf-8").read()
    assert 'id="empresas"' in src and "/api/vencimientos" in src
