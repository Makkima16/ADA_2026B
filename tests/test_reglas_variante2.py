"""Pruebas de las tres reglas de reparto del presupuesto de la Variante 2."""

import random

from aceleracion.base.resolver import InstanciaAceleracion
from aceleracion.variante2_presupuesto.variante2 import resolver_variante2
from auditoria.base.lectura import Instancia
from auditoria.variante1_ponderada.lectura_ponderada import OpcionesAuditoria, TIPO_COMPLETA


def _instancia_aleatoria(rng):
    n, r = rng.randint(2, 9), rng.randint(1, 6)
    S = [set(rng.sample(range(1, r + 1), rng.randint(1, r))) for _ in range(n)]
    S[0] |= set(range(1, r + 1)) - set().union(*S)
    t = [rng.randint(1, 20) for _ in range(n)]
    d = [rng.randint(0, x) for x in t]
    c = [rng.randint(0, 9) for _ in range(n)]
    costos = [rng.randint(1, 9) for _ in range(n)]
    etapas = InstanciaAceleracion("aleatorio", t, c, d, 0)
    opciones = OpcionesAuditoria(
        instancia=Instancia("aleatorio", r, S), costos=costos, tipo=[TIPO_COMPLETA] * n,
        interaccion=list(range(1, n + 1)), n=n, version="única",
    )
    return etapas, opciones, rng.randint(0, 45)


def test_reglas_respetan_presupuesto_cobertura_y_optimo():
    rng = random.Random(2026)
    revisadas = 0
    for _ in range(600):
        etapas, opciones, B = _instancia_aleatoria(rng)
        res = resolver_variante2(etapas, opciones, B)
        if not res.hay_solucion:
            assert res.reglas is None
            continue
        revisadas += 1
        S, r = opciones.instancia.S, opciones.instancia.r
        for plan in res.reglas:
            if plan.duracion is None:
                assert plan.regla == 1 and not res.hay_solucion_voraz
                continue
            assert set().union(*(S[j - 1] for j in plan.J)) == set(range(1, r + 1))
            assert plan.costo_auditoria + plan.costo_aceleracion <= B
            assert plan.duracion == sum(etapas.t) - sum(etapas.d[i - 1] for i in plan.aceleradas)
            assert plan.duracion >= res.duracion_final      # ninguna supera al exacto
        regla1, regla2, _ = res.reglas
        assert regla2.duracion == res.duracion_final
        if res.hay_solucion_voraz:
            assert regla1.duracion <= sum(etapas.t) - res.ahorro_con_voraz
    assert revisadas > 200
