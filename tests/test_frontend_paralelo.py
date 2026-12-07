"""Pruebas del visor local: página y rutas de la Variante 3 (etapas en paralelo)."""

import json
import os
import sys
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "frontend"))
import servidor  # noqa: E402


@pytest.fixture(scope="module")
def url():
    http = ThreadingHTTPServer(("127.0.0.1", 0), servidor.Visor)
    hilo = threading.Thread(target=http.serve_forever, daemon=True)
    hilo.start()
    yield "http://127.0.0.1:%d" % http.server_address[1]
    http.shutdown()
    http.server_close()


def _get(url, ruta):
    with urllib.request.urlopen(url + ruta) as r:
        return r.status, r.read().decode("utf-8")


def _post(url, texto, nombre="caso"):
    pedido = urllib.request.Request(url + "/api/paralelo/resolver",
                                    data=json.dumps({"texto": texto, "nombre": nombre}).encode("utf-8"),
                                    headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(pedido) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.load(e)


def _caso(flujo, n=3):
    return json.dumps({
        "parametros": {"presupuesto_aceleracion_B": 2},
        "flujo": [{"origen": u, "destino": v} for u, v in flujo],
        "etapas": [{"id": "E%d" % i, "duracion_normal": 4, "costo_aceleracion": 1,
                    "reduccion_tiempo_si_acelera": 1} for i in range(1, n + 1)],
    })


def test_pagina_y_estaticos(url):
    assert "¿Y si hay caminos en paralelo?" in _get(url, "/paralelo")[1]
    for archivo in ("paralelo.js", "paralelo.css"):
        assert _get(url, "/estatico/" + archivo)[0] == 200


@pytest.mark.parametrize("ruta", ["/", "/aceleracion", "/auditoria", "/aleatorios"])
def test_las_demas_paginas_enlazan_la_variante(url, ruta):
    assert 'href="/paralelo"' in _get(url, ruta)[1]


def test_ejemplos_se_resuelven(url):
    ejemplos = json.loads(_get(url, "/api/paralelo/ejemplos")[1])["ejemplos"]
    resultados = {}
    for e in ejemplos:
        codigo, datos = _post(url, e["texto"], e["nombre"])
        assert codigo == 200
        resultados[e["nombre"]] = datos
    ramas = resultados["ejemplo_ramas"]
    assert (ramas["exacto"]["duracion"], ramas["heuristica"]["duracion"]) == (8, 9)
    assert ramas["columnas"] == [0, 0, 1]
    razon = resultados["ejemplo_razon"]
    assert (razon["exacto"]["duracion"], razon["heuristica"]["duracion"]) == (8, 9)
    docente = resultados["entrada_G3_mochila_20_nodos"]
    assert (docente["exacto"]["ahorro"], docente["exacto"]["duracion"]) == (55, 446)


def test_sin_exacto_si_hay_muchas_etapas(url):
    codigo, datos = _post(url, _caso([], n=21))
    assert codigo == 200 and datos["exacto"] is None and datos["heuristica"]["valida"]


@pytest.mark.parametrize("texto, mensaje", [
    (_caso([("E1", "E2"), ("E2", "E1")]), "ciclo"),
    (_caso([("E1", "E7")]), "no es el id"),
    ("{esto no es json", "JSON"),
    (_caso([], n=201), "hasta 200"),
])
def test_errores_con_mensaje(url, texto, mensaje):
    codigo, datos = _post(url, texto)
    assert codigo == 400 and mensaje in datos["error"]
