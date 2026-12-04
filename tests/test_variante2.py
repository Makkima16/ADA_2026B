"""Pruebas unitarias de la Variante 2 (presupuesto conjunto de aceleración y auditoría)."""

from pathlib import Path

from aceleracion.aceleracion import resolver as resolver_p1
from aceleracion.lectura import leer_instancia as leer_p1
from aceleracion.lectura_variante2 import leer_instancia_variante2
from aceleracion.traza_variante2 import formatear_variante2
from aceleracion.variante2 import resolver_variante2
from auditoria.lectura_ponderada import OpcionesAuditoria, TIPO_UNICA
from auditoria.resolver import Instancia as InstanciaAuditoria
from aceleracion.resolver import InstanciaAceleracion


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