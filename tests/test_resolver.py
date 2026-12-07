"""Pruebas de la salida por caso (resolver + formato de la evidencia)."""

from auditoria.base.auditoria import N_MAX_FUERZA_BRUTA
from auditoria.base.resolver import Instancia, resolver_caso
from auditoria.base.traza import formatear_resultado

CLASICA = Instancia("clasica", 6, [{1, 2, 4, 5}, {1, 2, 3}, {4, 5, 6}])


def test_resultado_caso_factible():
    res = resolver_caso(CLASICA)
    assert res.factible and res.cubre
    assert res.J == [1, 2, 3]
    assert res.tiempo_s >= 0.0
    assert len(res.optimo) == 2
    assert len(res.J) <= res.cota * len(res.optimo) + 1e-9


def test_caso_no_factible_no_ejecuta_el_voraz():
    res = resolver_caso(Instancia("sin_cobertura", 4, [{1, 2}, {2, 3}]))
    assert not res.factible
    assert res.sin_cubrir == {4}
    assert res.J == [] and res.pasos == []
    assert "NO factible" in formatear_resultado(res)


def test_sin_optimo_si_no_hay_como_calcularlo_o_no_se_pide():
    n_grande_r_chico = Instancia("a", 1, [{1}] * (N_MAX_FUERZA_BRUTA + 1))           # n > 12 pero r <= 16: subconjuntos de categorías
    res = resolver_caso(n_grande_r_chico)
    assert res.optimo == [1] and res.optimo_metodo == "subconjuntos de categorías"
    grande = Instancia("grande", 17, [set(range(1, 10)), set(range(10, 18))] + [{1}] * (N_MAX_FUERZA_BRUTA - 1))   # n = 13 y r = 17
    assert resolver_caso(grande).optimo is None
    assert resolver_caso(CLASICA, comparar_con_optimo=False).optimo is None


def test_formatear_resultado_incluye_lo_pedido_por_la_guia():
    texto = formatear_resultado(resolver_caso(CLASICA))
    assert "Caso: clasica" in texto
    assert "Paso 1: interacción 1" in texto
    assert "Interacciones auditadas: [1, 2, 3] (3)" in texto
    assert "Cubre todas las categorías: sí" in texto
    assert "Tiempo:" in texto
    assert "Óptimo (fuerza bruta): [2, 3] (2)" in texto
    assert "Cota H(d):" in texto


def test_traza_con_nombres_cuando_la_instancia_los_trae():
    inst = Instancia("con_ids", 3, [{1, 2}, {3}],
                     ids_interaccion=("E01", "E02"),
                     ids_categoria=("R01", "R02", "R03"),
                     nombres_categoria=("sesgo", "privacidad", "formato"))
    texto = formatear_resultado(resolver_caso(inst))
    assert "interacción 1 (E01)" in texto
    assert "categorías nuevas {R01, R02}" in texto
    assert "categoría R03 (formato) -> interacción E02" in texto
    assert "[1, 2] (2): E01, E02" in texto


def test_traza_sin_nombres_no_cambia():
    texto = formatear_resultado(resolver_caso(CLASICA))
    assert "Paso 1: interacción 1 | categorías nuevas {1, 2, 4, 5}" in texto
    assert "categoría 3 -> interacción 2" in texto
    assert "(E" not in texto
