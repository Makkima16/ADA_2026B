"""Pruebas unitarias de la Variante 2 (presupuesto conjunto de aceleración y auditoría)."""

import math
import random
from pathlib import Path

from aceleracion.base.aceleracion import resolver as resolver_p1
from aceleracion.base.lectura import leer_instancia as leer_p1
from aceleracion.variante2_presupuesto.lectura_variante2 import leer_instancia_variante2
from aceleracion.variante2_presupuesto.traza_variante2 import formatear_variante2
from aceleracion.variante2_presupuesto.variante2 import resolver_variante2
from auditoria.variante1_ponderada.lectura_ponderada import OpcionesAuditoria, TIPO_COMPLETA, TIPO_PARCIAL, TIPO_UNICA
from auditoria.base.resolver import Instancia as InstanciaAuditoria
from aceleracion.base.resolver import InstanciaAceleracion


def _caso_sintetico(costos_auditoria, B_conjunto):
    inst_p1 = InstanciaAceleracion(
        nombre="sintetico",
        t=[10, 12, 8, 15],
        c=[4, 6, 3, 7],
        d=[3, 5, 2, 6],
        B=10,
        ids_etapa=("E01", "E02", "E03", "E04"),
    )
    inst_aud = InstanciaAuditoria(
        nombre="sintetico",
        r=3,
        S=[{1, 2}, {2, 3}, {1}, {3}],
        ids_interaccion=("E01", "E02", "E03", "E04"),
    )
    opciones = OpcionesAuditoria(
        instancia=inst_aud,
        costos=list(costos_auditoria),
        interaccion=[1, 2, 3, 4],
        tipo=[TIPO_UNICA] * 4,
        n=4,
        original=inst_aud,
        version="única",
        n_parciales=0,
    )
    return inst_p1, opciones, B_conjunto


def test_auditoria_costo_cero_igual_a_parte1():
    """Con auditoría de costo ~0, la Variante 2 debe dar exactamente el mismo ahorro y duración que la Parte 1."""
    inst_p1, opciones, B = _caso_sintetico([0, 0, 0, 0], B_conjunto=10)
    res_p1 = resolver_p1(inst_p1.t, inst_p1.c, inst_p1.d, B)
    res_v2 = resolver_variante2(inst_p1, opciones, B)

    assert res_v2.hay_solucion is True
    assert res_v2.a_estrella == 0
    assert res_v2.B_restante_exacto == B
    assert res_v2.ahorro_exacto == res_p1["ahorro"]
    assert res_v2.duracion_final == res_p1["duracion_final"]
    assert res_v2.aceleradas == res_p1["aceleradas"]


def test_a_estrella_mayor_que_B_avisa_sin_solucion():
    """Si a* > B, debe informar que no hay solución."""
    # Cubrir {1, 2, 3}: E02 ({2,3}, costo 20) + E03 ({1}, costo 12) = 32 > B = 30
    inst_p1, opciones, B = _caso_sintetico([15, 20, 12, 18], B_conjunto=30)
    res_v2 = resolver_variante2(inst_p1, opciones, B)

    assert res_v2.hay_solucion is False
    assert res_v2.a_estrella == 32
    assert "no hay solución" in res_v2.motivo_sin_solucion.lower()
    traza = formatear_variante2(res_v2)
    assert "no hay solución" in traza.lower()


def test_perdida_real_no_supera_perdida_teorica():
    """Cuando el voraz cabe en B, la pérdida real debe ser >= 0 y <= cota teórica."""
    inst_p1, opciones, B = _caso_sintetico([5, 6, 4, 4], B_conjunto=20)
    res_v2 = resolver_variante2(inst_p1, opciones, B)

    assert res_v2.hay_solucion is True
    assert res_v2.a_estrella == 9  # E01 (5) + E04 (4) = 9 -> cubre {1,2,3}
    assert res_v2.B_restante_exacto == 11
    assert res_v2.hay_solucion_voraz is True
    assert 0 <= res_v2.perdida_real <= res_v2.perdida_teorica_max

def test_caso_profesora_completas_y_parciales():
    """Prueba sobre el caso oficial de la profesora si existe en casos/."""
    ruta = Path(__file__).resolve().parents[1] / "casos" / "entrada_G3_mochila_20_nodos.json"
    if not ruta.exists():
        return
    inst = leer_instancia_variante2(ruta)
    assert inst is not None
    assert inst.B_conjunto == 100

    res_comp = resolver_variante2(inst.instancia_p1, inst.opciones_auditoria.solo_completas(), inst.B_conjunto)
    res_parc = resolver_variante2(inst.instancia_p1, inst.opciones_auditoria, inst.B_conjunto)

    assert res_comp.hay_solucion is True
    assert res_parc.hay_solucion is True
    # Con opciones parciales disponibles, a* nunca puede ser mayor que con solo completas
    assert res_parc.a_estrella <= res_comp.a_estrella
    # Por lo tanto el presupuesto restante y el ahorro con parciales son >= que con solo completas
    assert res_parc.ahorro_exacto >= res_comp.ahorro_exacto
    assert "Tiempo total Variante 2" in formatear_variante2(res_parc)


def test_traza_texto_cota_del_voraz():
    """La línea de la cota debe decir que el voraz gasta a lo sumo H(d) * a*."""
    inst_p1, opciones, B = _caso_sintetico([5, 6, 4, 4], B_conjunto=20)
    res_v2 = resolver_variante2(inst_p1, opciones, B)
    traza = formatear_variante2(res_v2)
    assert "costo máximo garantizado del voraz: H(d) * a* = %g)" % (res_v2.cota_Hd * res_v2.a_estrella) in traza
    assert "sobrecosto máximo garantizado" not in traza


def _optimo_conjunto_fuerza_bruta(t, c, d, B, r, S, a):
    """Óptimo exacto de la Variante 2, independiente de src/.

    Recorre todos los subconjuntos de opciones de auditoría y, para cada uno que cubre
    las r categorías y cabe en B, todos los subconjuntos de etapas con el presupuesto
    que sobra. Devuelve el mejor ahorro, o None si ninguna combinación es factible.
    """
    n, q = len(t), len(a)
    todas = set(range(1, r + 1))
    mejor = None
    for mascara_a in range(1 << q):
        J = [k for k in range(1, q + 1) if mascara_a >> (k - 1) & 1]
        cubiertas = set()
        for k in J:
            cubiertas |= S[k - 1]
        if cubiertas != todas:
            continue
        costo_a = sum(a[k - 1] for k in J)
        restante = B - costo_a
        if restante < -1e-9:
            continue
        restante = max(0, int(math.floor(restante + 1e-9)))
        for mascara_e in range(1 << n):
            A = [i for i in range(1, n + 1) if mascara_e >> (i - 1) & 1]
            if sum(c[i - 1] for i in A) <= restante:
                ahorro = sum(d[i - 1] for i in A)
                if mejor is None or ahorro > mejor:
                    mejor = ahorro
    return mejor


def _caso_aleatorio(rng, familia):
    """Instancia pequeña aleatoria (n <= 6, r <= 5, q <= 6) con costos según la familia."""
    n = rng.randint(1, 6)
    r = rng.randint(1, 5)
    q = rng.randint(1, 6)
    t = [rng.randint(1, 10) for _ in range(n)]
    c = [rng.randint(1, 8) for _ in range(n)]
    d = [rng.randint(0, t[i]) for i in range(n)]
    B = rng.randint(0, 30)
    S = [set(rng.sample(range(1, r + 1), rng.randint(1, r))) for _ in range(q)]
    for categoria in range(1, r + 1):      # cada categoría en al menos una opción
        S[rng.randrange(q)].add(categoria)
    if familia == "enteros":
        a = [rng.randint(1, 9) for _ in range(q)]
    elif familia == "decimales":
        a = [rng.randrange(1, 19) * 0.5 for _ in range(q)]
    else:                                  # "ceros": ceros mezclados con positivos
        a = [0 if rng.random() < 0.4 else rng.randint(1, 9) for _ in range(q)]
    inst_p1 = InstanciaAceleracion("aleatorio", t, c, d, B)
    inst_aud = InstanciaAuditoria("aleatorio", r, [set(s) for s in S])
    opciones = OpcionesAuditoria(
        instancia=inst_aud,
        costos=list(a),
        interaccion=list(range(1, q + 1)),
        tipo=[TIPO_UNICA] * q,
        n=q,
        original=inst_aud,
        version="única",
        n_parciales=0,
    )
    return inst_p1, opciones, B


def test_fuerza_bruta_conjunta():
    """Contra una fuerza bruta conjunta e independiente: hay_solucion y ahorro_exacto coinciden."""
    rng = random.Random(20261205)
    for familia in ("enteros", "decimales", "ceros"):
        for _ in range(150):
            inst_p1, opciones, B = _caso_aleatorio(rng, familia)
            res_v2 = resolver_variante2(inst_p1, opciones, B)
            mejor = _optimo_conjunto_fuerza_bruta(
                inst_p1.t, inst_p1.c, inst_p1.d, B,
                opciones.instancia.r, opciones.instancia.S, opciones.costos,
            )
            assert res_v2.hay_solucion == (mejor is not None)
            if res_v2.hay_solucion:
                assert res_v2.ahorro_exacto == mejor
                if res_v2.perdida_real is not None:
                    assert 0 <= res_v2.perdida_real <= res_v2.perdida_teorica_max


def test_auditoria_costo_cero_respeta_exclusividad():
    """Con costo 0, ni el óptimo ni el voraz eligen la parcial y la completa de la misma interacción."""
    inst_p1 = InstanciaAceleracion("sintetico", [10, 12], [4, 6], [3, 5], 10,
                                    ids_etapa=("E01", "E02"))
    inst_aud = InstanciaAuditoria("sintetico", 2, [{1, 2}, {2}],
                                  ids_interaccion=("E01", "E02"))
    expandida = InstanciaAuditoria("sintetico", 2, [{1, 2}, {2}, {1}],
                                   ids_interaccion=("E01 (completa)", "E02 (completa)", "E01 (parcial)"))
    opciones = OpcionesAuditoria(expandida, [0, 0, 0], [1, 2, 1],
                                 [TIPO_COMPLETA, TIPO_COMPLETA, TIPO_PARCIAL], 2, inst_aud, "con parciales", 1)
    res_v2 = resolver_variante2(inst_p1, opciones, B_conjunto=10)

    assert res_v2.hay_solucion is True
    assert res_v2.a_estrella == 0
    assert res_v2.costo_voraz_auditoria == 0
    for J in (res_v2.J_optimo, res_v2.J_voraz):
        assert 1 in J                    # la completa de la interacción 1 es gratis y se audita
        assert not ({1, 3} <= set(J))    # nunca la parcial junto con su completa

def test_medicion_de_tiempo_cubre_cinco_tamanos_por_termino():
    from aceleracion.base.experimento_graficas import medir_variante2_tiempo

    filas = medir_variante2_tiempo(semilla=2026, repeticiones=1)
    metodo = {
        "a_estrella_fuerza_bruta_vs_q": "fuerza bruta",
        "a_estrella_subconjuntos_vs_r": "subconjuntos de categorías",
    }
    familias = {f["familia"] for f in filas}
    assert familias == set(metodo) | {"dp_vs_n"}
    for familia in familias:
        puntos = [f for f in filas if f["familia"] == familia]
        assert len({f["tamano"] for f in puntos}) >= 5
        assert all(f["tiempo_s"] > 0 and f["valor_teorico"] > 0 for f in puntos)
        if familia in metodo:
            assert {f["metodo_a_estrella"] for f in puntos} == {metodo[familia]}
