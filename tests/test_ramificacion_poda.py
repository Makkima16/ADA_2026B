"""Pruebas de la ramificación y poda usada por la Variante 2 para calcular a*."""

import random

import pytest

from aceleracion.base.resolver import InstanciaAceleracion
from aceleracion.variante2_presupuesto.variante2 import resolver_variante2
from auditoria.base.auditoria import verificar_factibilidad
from auditoria.base.ramificacion_poda import METODO_RAMIFICACION, minimo_por_ramificacion
from auditoria.base.verificacion_exacta import minimo_por_subconjuntos
from auditoria.variante1_ponderada.lectura_ponderada import OpcionesAuditoria
from auditoria.base.lectura import Instancia
from auditoria.variante1_ponderada.ponderada import fuerza_bruta_ponderada


def _instancia(rng, q, r):
    """Instancia factible con q opciones, r categorías y costos enteros."""
    while True:
        S = [set(rng.sample(range(1, r + 1), rng.randint(1, max(1, r // 2)))) for _ in range(q)]
        if verificar_factibilidad(r, S)[0]:
            return S, [rng.randint(1, 20) for _ in range(q)]


def _comprobar(r, S, a, costo, J):
    assert set().union(*(S[j - 1] for j in J)) == set(range(1, r + 1))
    assert costo == pytest.approx(sum(a[j - 1] for j in J))
    assert len(J) == len(set(J))


def test_coincide_con_la_fuerza_bruta():
    rng = random.Random(2026)
    for _ in range(300):
        q, r = rng.randint(3, 10), rng.randint(2, 9)
        S, a = _instancia(rng, q, r)
        costo, J = minimo_por_ramificacion(r, S, a)
        assert costo == pytest.approx(fuerza_bruta_ponderada(r, S, a)[0])
        _comprobar(r, S, a, costo, J)


def test_coincide_con_subconjuntos_de_categorias():
    rng = random.Random(2027)
    for _ in range(100):
        q, r = rng.randint(13, 30), rng.randint(8, 14)
        S, a = _instancia(rng, q, r)
        a = [x + 0.5 * rng.randint(0, 1) for x in a]               # también con costos decimales
        costo, J = minimo_por_ramificacion(r, S, a)
        assert costo == pytest.approx(minimo_por_subconjuntos(r, S, a)[0])
        _comprobar(r, S, a, costo, J)


def test_limite_de_nodos_y_no_factible():
    S, a = _instancia(random.Random(1), 30, 20)
    with pytest.raises(ValueError, match="límite"):
        minimo_por_ramificacion(20, S, a, limite_nodos=1)
    with pytest.raises(ValueError, match="no factible"):
        minimo_por_ramificacion(3, [{1, 2}], [1])


def test_variante2_con_muchas_opciones_y_categorias():
    S, a = _instancia(random.Random(2028), 40, 30)
    etapas = InstanciaAceleracion("grande", [10] * 40, [2] * 40, [1] * 40, 0)
    opciones = OpcionesAuditoria(Instancia("grande", 30, S), a, list(range(1, 41)), ["completa"] * 40, 40, version="única")
    resultado = resolver_variante2(etapas, opciones, 500)
    assert resultado.metodo_a_estrella == METODO_RAMIFICACION
    assert resultado.hay_solucion
    assert resultado.a_estrella <= resultado.costo_voraz_auditoria
    _comprobar(30, S, a, resultado.a_estrella, resultado.J_optimo)
