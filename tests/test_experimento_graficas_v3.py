"""Pruebas del experimento de gráficas de la Variante 3.

Corre main(["--rapido", ...]) sobre carpetas temporales y comprueba que se crean
los archivos, que el exacto nunca es peor que la heurística (razón >= 1) y que
indice.json registra los tres JSON de mediciones.
"""

import json
from pathlib import Path

import pytest

from aceleracion.variante3_paralelo.experimento_graficas import main

ARCHIVOS_SALIDA = (
    "tiempos_exacto.csv",
    "tiempos_heuristica.csv",
    "brecha.csv",
    "figura_v3_exacto.svg",
    "figura_v3_heuristica.svg",
    "figura_v3_comparacion.svg",
    "figura_v3_brecha.svg",
    "vista_previa.html",
)
ARCHIVOS_MEDICIONES = ("v3_exacto.json", "v3_heuristica.json", "v3_brecha.json")


@pytest.fixture(scope="module")
def corrida(tmp_path_factory):
    """Una sola corrida rápida compartida por las pruebas del módulo."""
    salida = tmp_path_factory.mktemp("s")
    mediciones = tmp_path_factory.mktemp("m")
    codigo = main(["--rapido", "--salida", str(salida / "parte3"), "--mediciones", str(mediciones)])
    return codigo, salida / "parte3", mediciones


def test_main_termina_bien(corrida):
    codigo, _, _ = corrida
    assert codigo == 0


def test_se_crean_los_archivos_de_salida(corrida):
    _, salida, _ = corrida
    for nombre in ARCHIVOS_SALIDA:
        assert (salida / nombre).is_file(), "falta %s" % nombre
        assert (salida / nombre).stat().st_size > 0


def test_se_crean_los_json_de_mediciones(corrida):
    _, _, mediciones = corrida
    for nombre in ARCHIVOS_MEDICIONES:
        assert (mediciones / nombre).is_file(), "falta %s" % nombre
        datos = json.loads((mediciones / nombre).read_text(encoding="utf-8"))
        assert datos["algoritmo"]
        assert datos["semilla"] == 2026
        assert "version" in datos
        assert datos["puntos"]


def test_indice_registra_los_tres_json(corrida):
    _, _, mediciones = corrida
    indice = json.loads((mediciones / "indice.json").read_text(encoding="utf-8"))
    assert set(ARCHIVOS_MEDICIONES) <= set(indice["experimentos"])


def test_el_exacto_nunca_es_peor_que_la_heuristica(corrida):
    """La razón duración_heurística/duración_óptima debe ser >= 1 en cada n."""
    _, _, mediciones = corrida
    brecha = json.loads((mediciones / "v3_brecha.json").read_text(encoding="utf-8"))
    assert brecha["puntos"], "sin puntos de brecha"
    for punto in brecha["puntos"]:
        assert punto["razon_media"] >= 1.0
        assert punto["razon_maxima"] >= 1.0
        assert 0.0 <= punto["porcentaje_optimo"] <= 100.0


def test_los_puntos_de_tiempo_tienen_los_campos(corrida):
    _, _, mediciones = corrida
    for nombre in ("v3_exacto.json", "v3_heuristica.json"):
        datos = json.loads((mediciones / nombre).read_text(encoding="utf-8"))
        for punto in datos["puntos"]:
            assert punto["tamano"] == punto["n"] if "tamano" in punto else True
        for punto in datos["puntos"]:
            for campo in ("tamano", "m", "tiempo_s", "valor_teorico", "cociente"):
                assert campo in punto, "falta %s en %s" % (campo, nombre)
            assert punto["tiempo_s"] > 0.0
            assert punto["valor_teorico"] > 0
            assert punto["cociente"] > 0.0
    heuristica = json.loads((mediciones / "v3_heuristica.json").read_text(encoding="utf-8"))
    for punto in heuristica["puntos"]:
        assert punto["pasos"] >= 0
