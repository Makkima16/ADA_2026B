"""Pruebas de las reglas 1, 2 y 3 de la sustentación (voraz ponderado)."""

import random

from auditoria.base.auditoria import cubre_todo
from auditoria.variante1_ponderada import ponderada
from auditoria.variante1_ponderada.ponderada import costo_de, voraz_ponderado


def instancias_pequenas(cuantas=60, semilla=2026):
    azar = random.Random(semilla)
    for _ in range(cuantas):
        n = azar.randint(2, 10)
        r = azar.randint(1, 8)
        S = [set(c for c in range(1, r + 1) if azar.random() < 0.35) for _ in range(n)]
        # si una categoría no la cubre nadie se la pongo a alguna, para que haya solución
        for c in range(1, r + 1):
            if not any(c in s for s in S):
                S[azar.randrange(n)].add(c)
        a = [azar.randint(1, 9) for _ in range(n)]
        yield r, S, a


def correr(monkeypatch, regla, r, S, a):
    monkeypatch.setenv("REGLA_PONDERADA", str(regla))
    return voraz_ponderado(r, S, a)


def test_las_tres_reglas_cubren_todo(monkeypatch):
    for regla in (1, 2, 3):
        for r, S, a in instancias_pequenas():
            J, costo, _ = correr(monkeypatch, regla, r, S, a)
            assert cubre_todo(r, S, J)
            assert costo == costo_de(a, J)
            assert ponderada.NOTAS_REGLA     # tiene que quedar escrito qué hizo


def test_regla1_no_queda_mas_cara_que_el_voraz(monkeypatch):
    # la regla 1 solo acepta cambios que bajan el costo
    for r, S, a in instancias_pequenas():
        normal = correr(monkeypatch, 0, r, S, a)[1]
        assert correr(monkeypatch, 1, r, S, a)[1] <= normal


def test_regla3_escoge_la_mitad_mas_barata(monkeypatch):
    # mitad 1 = {1, 2} cuesta 2, mitad 2 = {3, 4} cuesta 3
    r, S, a = 2, [{1}, {2}, {1, 2}, {1, 2}], [1, 1, 5, 3]
    assert correr(monkeypatch, 3, r, S, a)[:2] == ([1, 2], 2)


def test_sin_regla_queda_el_voraz_de_siempre(monkeypatch):
    monkeypatch.delenv("REGLA_PONDERADA", raising=False)
    r, S, a = 2, [{1}, {2}, {1, 2}], [1, 1, 3]
    assert voraz_ponderado(r, S, a)[:2] == ([1, 2], 2)
    assert not ponderada.NOTAS_REGLA
