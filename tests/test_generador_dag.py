"""Pruebas del generador de DAG (src/aceleracion/variante3_paralelo/generador_dag.py)."""

import pytest

from aceleracion.variante3_paralelo.generador_dag import (
    a_flujo,
    densidad_real,
    desde_flujo,
    generar_dag,
    generar_dag_con_m,
)


def es_aciclico(n, flujo):
    """Comprobación INDEPENDIENTE (algoritmo de Kahn), no usa el generador."""
    entrada = {v: 0 for v in range(1, n + 1)}
    sucesores = {v: [] for v in range(1, n + 1)}
    for u, v in flujo:
        entrada[v] += 1
        sucesores[u].append(v)
    cola = [v for v in entrada if entrada[v] == 0]
    visitados = 0
    while cola:
        u = cola.pop()
        visitados += 1
        for v in sucesores[u]:
            entrada[v] -= 1
            if entrada[v] == 0:
                cola.append(v)
    return visitados == n


def es_valido(n, flujo):
    """Etiquetas en 1..n, sin bucles (u, u) y sin aristas repetidas."""
    for u, v in flujo:
        if not (1 <= u <= n and 1 <= v <= n) or u == v:
            return False
    return len(set(flujo)) == len(flujo)


def test_reproducible_con_la_misma_semilla():
    assert generar_dag(15, 0.4, semilla=7) == generar_dag(15, 0.4, semilla=7)
    assert generar_dag_con_m(15, 30, semilla=7) == generar_dag_con_m(15, 30, semilla=7)


def test_semillas_distintas_dan_dags_distintos():
    assert generar_dag(15, 0.4, semilla=1) != generar_dag(15, 0.4, semilla=2)


def test_siempre_aciclico_y_valido():
    for n in range(1, 16):
        for semilla in range(40):
            for densidad in (0.0, 0.2, 0.5, 1.0):
                flujo = generar_dag(n, densidad, semilla)
                assert es_valido(n, flujo)
                assert es_aciclico(n, flujo)


def test_con_m_aciclico_y_exacto():
    for n in range(1, 13):
        maximo = n * (n - 1) // 2
        for m in {0, maximo // 2, maximo}:
            for semilla in range(20):
                flujo = generar_dag_con_m(n, m, semilla)
                assert len(flujo) == m
                assert es_valido(n, flujo)
                assert es_aciclico(n, flujo)


def test_densidad_cero_y_uno():
    assert generar_dag(10, 0.0) == []
    assert len(generar_dag(10, 1.0)) == 10 * 9 // 2


def test_n_igual_a_1_no_tiene_aristas():
    assert generar_dag(1, 1.0) == []
    assert generar_dag_con_m(1, 0) == []


def test_etiquetas_barajadas_no_asumen_orden_natural():
    flujo = generar_dag(10, 1.0, semilla=42)
    assert any(u > v for u, v in flujo)


def test_densidad_real_cercana_a_la_pedida():
    flujo = generar_dag(60, 0.3, semilla=42)
    assert 0.2 < densidad_real(60, flujo) < 0.4


def test_densidad_real_con_n_1():
    assert densidad_real(1, []) == 0.0


def test_a_flujo_y_desde_flujo():
    aristas = [(3, 1), (2, 4)]
    formato_caso = a_flujo(aristas)
    assert formato_caso == [
        {"origen": "E03", "destino": "E01"},
        {"origen": "E02", "destino": "E04"},
    ]
    assert desde_flujo(formato_caso) == aristas


def test_parametros_invalidos():
    with pytest.raises(ValueError):
        generar_dag(0)
    with pytest.raises(ValueError):
        generar_dag(5, densidad=1.5)
    with pytest.raises(ValueError):
        generar_dag(5, densidad=-0.1)
    with pytest.raises(ValueError):
        generar_dag_con_m(4, 7)          # máximo para n = 4 es 6
    with pytest.raises(ValueError):
        generar_dag_con_m(4, -1)