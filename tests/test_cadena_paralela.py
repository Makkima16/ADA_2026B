"""Pruebas de la Variante 3: lectura, ruta más larga, exacto, heurística, traza y contraejemplos."""

import json
import random
from itertools import combinations
from pathlib import Path

import pytest

from aceleracion.base.aceleracion import ErrorDeEntrada
from aceleracion.base.aceleracion import resolver as resolver_dp
from aceleracion.base.lectura import ErrorDeLectura
from aceleracion.variante3_paralelo.contraejemplo import buscar
from aceleracion.variante3_paralelo.exacto import N_MAX_EXACTO, exacto
from aceleracion.variante3_paralelo.heuristica import heuristica
from aceleracion.variante3_paralelo.lectura import leer_instancia, trae_datos
from aceleracion.variante3_paralelo.resolver import resolver_caso
from aceleracion.variante3_paralelo.ruta import ErrorDeCiclo, orden_topologico, ruta_mas_larga
from aceleracion.variante3_paralelo.traza import formatear_resultado

CASO_DOCENTE = Path(__file__).resolve().parents[1] / "casos" / "entrada_G3_mochila_20_nodos.json"


def dag_aleatorio(azar, n, densidad):
    """DAG con las etapas renumeradas al azar, para que el orden no sea 1..n."""
    etiquetas = list(range(1, n + 1))
    azar.shuffle(etiquetas)
    aristas = [(etiquetas[i], etiquetas[j]) for i in range(n) for j in range(i + 1, n)
               if azar.random() < densidad]
    azar.shuffle(aristas)
    return aristas


def mas_larga_enumerando(duraciones, aristas):
    """Referencia independiente: recorre todas las rutas posibles (solo para n pequeño)."""
    def desde(v):
        return duraciones[v - 1] + max((desde(w) for u, w in aristas if u == v), default=0)
    return max((desde(v) for v in range(1, len(duraciones) + 1)), default=0)


def escribir_caso(tmp_path, flujo, n=3):
    etapas = [{"id": "E%d" % i, "duracion_normal": 5, "costo_aceleracion": 1,
               "reduccion_tiempo_si_acelera": 1} for i in range(1, n + 1)]
    datos = {"parametros": {"presupuesto_aceleracion_B": 2}, "etapas": etapas}
    if flujo is not None:
        datos["flujo"] = [{"origen": u, "destino": v} for u, v in flujo]
    ruta = tmp_path / "caso.json"
    ruta.write_text(json.dumps(datos), encoding="utf-8")
    return ruta


def rutas_completas(n, aristas):
    """Todas las rutas de una etapa sin predecesores a una sin sucesores."""
    sucesores = {v: [w for u, w in aristas if u == v] for v in range(1, n + 1)}
    con_predecesor = {w for _, w in aristas}

    def seguir(ruta):
        if not sucesores[ruta[-1]]:
            yield ruta
        for w in sucesores[ruta[-1]]:
            yield from seguir(ruta + [w])

    return [r for v in range(1, n + 1) if v not in con_predecesor for r in seguir([v])]


def test_ruta_mas_larga_contra_enumeracion():
    azar = random.Random(2026)
    for _ in range(500):
        n = azar.randint(1, 8)
        aristas = dag_aleatorio(azar, n, azar.choice((0.1, 0.35, 0.7)))
        duraciones = [azar.randint(0, 9) for _ in range(n)]
        longitud, camino = ruta_mas_larga(duraciones, aristas)
        assert longitud == mas_larga_enumerando(duraciones, aristas)
        assert sum(duraciones[v - 1] for v in camino) == longitud
        assert all((u, v) in aristas for u, v in zip(camino, camino[1:]))
        assert camino == min(r for r in rutas_completas(n, aristas)
                             if sum(duraciones[v - 1] for v in r) == longitud)


def test_ruta_critica_lexicografica_no_se_decide_por_el_final():
    # Dos rutas de la misma longitud: 1 -> 4 y 2 -> 3. Gana 1 -> 4, aunque termine en una etapa mayor.
    assert ruta_mas_larga([1, 1, 1, 1], [(1, 4), (2, 3)]) == (2, [1, 4])


def test_orden_topologico_respeta_las_aristas():
    azar = random.Random(7)
    for _ in range(200):
        n = azar.randint(1, 12)
        aristas = dag_aleatorio(azar, n, 0.3)
        orden = orden_topologico(n, aristas)
        assert sorted(orden) == list(range(1, n + 1))
        assert all(orden.index(u) < orden.index(v) for u, v in aristas)


def test_ramas_paralelas_y_desempate():
    rombo = [(1, 2), (1, 3), (2, 4), (3, 4)]
    assert ruta_mas_larga([1, 2, 5, 1], rombo) == (7, [1, 3, 4])
    assert ruta_mas_larga([1, 5, 5, 1], rombo) == (7, [1, 2, 4])  # empate: la lexicográficamente menor


def test_casos_borde():
    assert ruta_mas_larga([], []) == (0, [])
    assert ruta_mas_larga([3, 8, 8], []) == (8, [2])


@pytest.mark.parametrize("aristas", [
    [(1, 1)],
    [(1, 2), (2, 1)],
    [(1, 2), (2, 3), (3, 4), (4, 2), (4, 5)],
])
def test_ciclo_detectado_y_es_real(aristas):
    with pytest.raises(ErrorDeCiclo) as error:
        orden_topologico(5, aristas)
    ciclo = error.value.ciclo
    assert all(par in aristas for par in zip(ciclo, ciclo[1:] + ciclo[:1]))


def test_caso_docente_es_una_cadena():
    inst = leer_instancia(CASO_DOCENTE)
    assert inst.aristas == [(i, i + 1) for i in range(1, 20)]
    longitud, camino = ruta_mas_larga(inst.t, inst.aristas)
    assert longitud == sum(inst.t) == 501
    assert camino == list(range(1, 21))


def test_lectura_convierte_ids_a_numeros(tmp_path):
    inst = leer_instancia(escribir_caso(tmp_path, [("E3", "E1"), ("E3", "E2")]))
    assert inst.aristas == [(3, 1), (3, 2)]


@pytest.mark.parametrize("flujo, mensaje", [
    (None, "falta 'flujo'"),
    ([("E1", "E9")], "no es el id"),
    ([("E1", "E2"), ("E1", "E2")], "repetida"),
    ([("E1", "E2"), ("E2", "E3"), ("E3", "E1")], "ciclo"),
])
def test_lectura_rechaza_flujos_invalidos(tmp_path, flujo, mensaje):
    with pytest.raises(ErrorDeLectura, match=mensaje):
        leer_instancia(escribir_caso(tmp_path, flujo))


def test_trae_datos(tmp_path):
    assert trae_datos(escribir_caso(tmp_path, []))
    assert not trae_datos(escribir_caso(tmp_path, None))


def instancia_aleatoria(azar, n, aristas):
    t = [azar.randint(0, 12) for _ in range(n)]
    c = [azar.randint(0, 6) for _ in range(n)]
    d = [azar.randint(0, ti) for ti in t]
    return t, c, d, aristas, azar.randint(0, 15)


def optimo_independiente(t, c, d, aristas, B):
    """Referencia: (duración, costo) mínimos probando subconjuntos y rutas sin usar `ruta`."""
    mejores = []
    for k in range(len(t) + 1):
        for A in combinations(range(1, len(t) + 1), k):
            costo = sum(c[i - 1] for i in A)
            if costo <= B:
                duraciones = [t[i] - (d[i] if i + 1 in A else 0) for i in range(len(t))]
                mejores.append((mas_larga_enumerando(duraciones, aristas), costo))
    return min(mejores)


def comprobar_solucion(t, c, d, aristas, B, aceleradas, duracion, costo):
    duraciones = [t[i] - (d[i] if i + 1 in aceleradas else 0) for i in range(len(t))]
    assert len(set(aceleradas)) == len(aceleradas)
    assert costo == sum(c[i - 1] for i in aceleradas) <= B
    assert duracion == mas_larga_enumerando(duraciones, aristas)


def test_exacto_y_heuristica_contra_referencia():
    azar = random.Random(2026)
    for _ in range(300):
        n = azar.randint(0, 7)
        datos = instancia_aleatoria(azar, n, dag_aleatorio(azar, n, 0.35))
        aceleradas, duracion, costo = exacto(*datos)
        comprobar_solucion(*datos, aceleradas, duracion, costo)
        assert (duracion, costo) == optimo_independiente(*datos)

        aceleradas_h, duracion_h, costo_h, pasos = heuristica(*datos)
        comprobar_solucion(*datos, aceleradas_h, duracion_h, costo_h)
        assert duracion_h >= duracion
        assert sorted(p.etapa for p in pasos) == aceleradas_h
        assert all(p.etapa in p.ruta and p.duracion_despues <= p.duracion_antes for p in pasos)


def test_exacto_en_cadenas_coincide_con_la_parte_1():
    azar = random.Random(11)
    for _ in range(200):
        n = azar.randint(1, 9)
        t, c, d, aristas, B = instancia_aleatoria(azar, n, [(i, i + 1) for i in range(1, n)])
        assert exacto(t, c, d, aristas, B)[1] == resolver_dp(t, c, d, B)["duracion_final"]


def test_exacto_empate_menor_costo_y_luego_primero_encontrado():
    # En una cadena las tres etapas ahorran lo mismo y solo alcanza para una.
    cadena = [(1, 2), (2, 3)]
    assert exacto([5, 5, 5], [3, 2, 2], [1, 1, 1], cadena, 3) == ([2], 14, 2)


def test_heuristica_razon_costo_cero_y_empate():
    cadena = [(1, 2), (2, 3)]
    # La etapa 3 cuesta 0 (razón infinita); las otras dos empatan en razón y gana la de mayor d.
    pasos = heuristica([9, 9, 9], [2, 4, 0], [3, 6, 1], cadena, 6)[3]
    assert [p.etapa for p in pasos] == [3, 2, 1]
    # Con la misma razón y la misma reducción gana el menor índice.
    pasos = heuristica([9, 9, 9], [2, 2, 2], [3, 3, 3], cadena, 2)[3]
    assert [p.etapa for p in pasos] == [1]


def test_heuristica_ignora_etapas_sin_reduccion():
    assert heuristica([4], [0], [0], [], 5) == ([], 4, 0, [])


def test_exacto_rechaza_n_grande():
    n = N_MAX_EXACTO + 1
    with pytest.raises(ErrorDeEntrada, match="solo admite"):
        exacto([1] * n, [1] * n, [1] * n, [], 1)


def test_caso_docente_resultado_y_traza():
    resultado = resolver_caso(leer_instancia(CASO_DOCENTE))
    assert (resultado.exacto.ahorro, resultado.exacto.duracion) == (55, 446)
    assert resultado.exacto.valida and resultado.heuristica.valida
    texto = formatear_resultado(resultado)
    assert "Duración final: 446 (ahorro 55)" in texto
    assert "Traza de la heurística" in texto


@pytest.mark.parametrize("clase, n, optimo, heuristico", [("cualquiera", 2, 8, 9), ("ramas", 3, 8, 9)])
def test_contraejemplos_reproducibles_y_reales(clase, n, optimo, heuristico):
    inst = buscar(clase)
    datos = (inst.t, inst.c, inst.d, inst.aristas, inst.B)
    assert len(inst.t) == n
    assert optimo_independiente(*datos)[0] == optimo
    assert heuristica(*datos)[1] == heuristico
