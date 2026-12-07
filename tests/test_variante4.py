"""Pruebas de la Variante 4 (ramas que se cruzan)."""

import random
from itertools import combinations
from pathlib import Path

import pytest

from aceleracion.base.aceleracion import ErrorDeEntrada, resolver as resolver_dp
from aceleracion.variante3_paralelo.lectura import InstanciaDAG, leer_instancia
from aceleracion.variante3_paralelo.ruta import ruta_mas_larga
from aceleracion.variante4_cruces.traza import formatear_variante4
from aceleracion.variante4_cruces.variante4 import (
    MAX_RUTAS_LISTADAS, contar_rutas, listar_rutas, mochila_sobre_ruta, resolver_variante4)

SIMULADO = Path(__file__).resolve().parents[1] / "pruebas" / "casos_propios" / "variante4" / "simulado_cruces.json"


def instancia_aleatoria(azar, n):
    aristas = [(u, v) for u in range(1, n + 1) for v in range(u + 1, n + 1) if azar.random() < 0.4]
    t = [azar.randint(1, 9) for _ in range(n)]
    c = [azar.randint(0, 5) for _ in range(n)]
    d = [azar.randint(0, x) for x in t]
    return InstanciaDAG("aleatoria", t, c, d, azar.randint(0, 12), aristas)


def mejor_duracion_de_la_ruta(inst, ruta):
    """Fuerza bruta sobre las etapas de la ruta: la menor duración que se puede lograr en ella."""
    mejor = sum(inst.t[i - 1] for i in ruta)
    for k in range(1, len(ruta) + 1):
        for elegidas in combinations(ruta, k):
            if sum(inst.c[i - 1] for i in elegidas) <= inst.B:
                mejor = min(mejor, sum(inst.t[i - 1] for i in ruta) - sum(inst.d[i - 1] for i in elegidas))
    return mejor


def test_mochila_es_optima_en_la_ruta_y_acota_el_optimo_del_flujo():
    azar = random.Random(2026)
    for _ in range(300):
        inst = instancia_aleatoria(azar, azar.randint(1, 8))
        r = resolver_variante4(inst)
        m = r.sobre_ruta_original
        assert m.costo <= inst.B and set(m.aceleradas) <= set(m.ruta)
        assert m.duracion_ruta_despues == mejor_duracion_de_la_ruta(inst, m.ruta)
        # Cota inferior y superior del óptimo del flujo completo.
        assert m.duracion_ruta_despues <= r.base.exacto.duracion <= m.duracion_flujo


def test_en_una_cadena_coincide_con_la_parte_1():
    t, c, d, B = [9, 7, 8], [3, 2, 4], [4, 3, 6], 6
    inst = InstanciaDAG("cadena", t, c, d, B, [(1, 2), (2, 3)])
    r = resolver_variante4(inst)
    esperado = resolver_dp(t, c, d, B)["duracion_final"]
    assert r.sobre_ruta_original.duracion_ruta_despues == r.sobre_ruta_original.duracion_flujo == esperado
    assert r.total_rutas == 1


def test_conteo_de_rutas_contra_el_listado():
    azar = random.Random(7)
    for _ in range(300):
        inst = instancia_aleatoria(azar, azar.randint(1, 9))
        rutas = listar_rutas(len(inst.t), inst.aristas)
        assert contar_rutas(len(inst.t), inst.aristas) == len(rutas)
        assert rutas == sorted(rutas)
        duraciones = [sum(inst.t[i - 1] for i in ruta) for ruta in rutas]
        assert max(duraciones) == ruta_mas_larga(inst.t, inst.aristas)[0]


def test_con_demasiadas_rutas_no_se_listan():
    n = 12
    todas = [(u, v) for u in range(1, n + 1) for v in range(u + 1, n + 1)]
    r = resolver_variante4(InstanciaDAG("densa", [3] * n, [1] * n, [1] * n, 4, todas))
    assert r.total_rutas > MAX_RUTAS_LISTADAS and r.rutas is None
    assert "No se listan" in formatear_variante4(r)


def test_rechaza_una_secuencia_que_no_es_ruta():
    inst = InstanciaDAG("rombo", [1, 1, 1], [1, 1, 1], [1, 1, 1], 1, [(1, 2), (1, 3)])
    with pytest.raises(ErrorDeEntrada, match="no es una ruta"):
        mochila_sobre_ruta(inst, [2, 3])


def test_caso_simulado_la_mochila_sobre_una_ruta_engana():
    r = resolver_variante4(leer_instancia(SIMULADO))
    m = r.sobre_ruta_original
    assert (r.base.exacto.duracion, r.base.heuristica.duracion) == (16, 22)
    assert (m.duracion_ruta_despues, m.duracion_flujo) == (12, 30)
    assert r.total_rutas == 4
    texto = formatear_variante4(r)
    assert "Variante 4: etapas en paralelo con cruces" in texto
    assert "La ruta promete 12, pero el flujo dura 30" in texto
    assert "Traza de la heurística" in texto
