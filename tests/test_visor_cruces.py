"""Páginas de las Variantes 1 y 4 del visor y menú común a todas las páginas."""

import json
import threading
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

import sys

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "frontend"))
sys.path.insert(0, str(RAIZ / "src"))

import servidor  # noqa: E402

PAGINAS = ["/", "/resultados", "/aceleracion", "/auditoria", "/ponderada", "/conjunto", "/paralelo", "/cruces",
           "/graficas", "/aleatorios"]


@pytest.fixture(scope="module")
def url():
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), servidor.Visor)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield "http://127.0.0.1:%d" % httpd.server_address[1]
    httpd.shutdown()


def _texto(url, ruta):
    with urllib.request.urlopen(url + ruta) as r:
        return r.read().decode("utf-8")


@pytest.mark.parametrize("pagina", PAGINAS)
def test_todas_las_paginas_tienen_el_menu_completo(url, pagina):
    cuerpo = _texto(url, pagina)
    for destino in PAGINAS[1:]:
        assert 'href="%s"' % destino in cuerpo


def test_variante4_compara_una_ruta_con_el_optimo(url):
    ejemplo = json.loads(_texto(url, "/api/cruces/ejemplos"))["ejemplos"][0]
    pedido = urllib.request.Request(url + "/api/cruces/resolver", headers={"Content-Type": "application/json"},
                                    data=json.dumps({"texto": ejemplo["texto"], "nombre": ejemplo["nombre"]}).encode("utf-8"))
    with urllib.request.urlopen(pedido) as r:
        d = json.load(r)
    assert d["mochila"]["promete"] <= d["exacto"]["duracion"] <= d["mochila"]["duracion"]
    assert d["rutas"]["total"] == len(d["rutas"]["filas"])
    maximos = [max(f["duraciones"][k] for f in d["rutas"]["filas"]) for k in range(len(d["rutas"]["columnas"]))]
    assert maximos == [d["duracion_original"], d["mochila"]["duracion"], d["heuristica"]["duracion"], d["exacto"]["duracion"]]


def test_el_selector_de_casos_aleatorios_esta_conectado(url):
    script = _texto(url, "/estatico/aleatorios.js")
    for control in ("#sel-caso", "#caso-ant", "#caso-sig"):
        assert '$("%s").addEventListener' % control in script
