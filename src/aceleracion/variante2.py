"""Variante 2 — Presupuesto conjunto de aceleración y auditoría.  [Integrante 1]

Un solo presupuesto entero B debe cubrir tanto la auditoría (cubrir todas las
categorías de riesgo) como la aceleración de etapas de la cadena.

Idea del algoritmo exacto:
1. Hallar el costo mínimo exacto a* de una auditoría factible (Variante 1 exacta,
   usando `auditoria.verificacion_exacta.optimo_de_referencia`).
2. Si la auditoría no es factible o si a* > B, no existe solución factible y se avisa.
3. Con el presupuesto restante B_dp = B - a*, ejecutar la DP exacta de la Parte 1
   (`aceleracion.aceleracion.resolver`) sin modificarla.

Además se ejecuta el voraz ponderado (`auditoria.ponderada.voraz_ponderado` +
`depurar`) para medir cuánto ahorro de aceleración se pierde si, en lugar de
pagar el óptimo a*, se usa el voraz (que puede gastar hasta H(d) * a*).
"""

import math
import time
from dataclasses import dataclass
from typing import List, Optional, Sequence

from auditoria.auditoria import cota_aproximacion, verificar_factibilidad
from auditoria.lectura_ponderada import OpcionesAuditoria
from auditoria.opciones import depurar
from auditoria.ponderada import voraz_ponderado
from auditoria.verificacion_exacta import optimo_de_referencia

from .aceleracion import resolver as resolver_dp
from .resolver import InstanciaAceleracion


@dataclass(frozen=True)
class ResultadoVariante2:
    nombre: str
    version_auditoria: str                # "solo completas", "con parciales" o "única"
    n: int
    r: int
    q: int                                # número total de opciones de auditoría
    B_conjunto: int
    factible_auditoria: bool
    hay_solucion: bool                    # True si factible_auditoria y a* <= B_conjunto
    motivo_sin_solucion: str              # vacío si hay_solucion; mensaje claro si no
    a_estrella: Optional[float]           # costo mínimo exacto de auditoría (a*)
    J_optimo: Optional[List[int]]         # interacciones elegidas en a*
    metodo_a_estrella: str                # fuerza bruta o subconjuntos de categorías
    costo_voraz_auditoria: Optional[float]  # costo real del voraz ponderado tras depurar
    J_voraz: Optional[List[int]]
    B_restante_exacto: Optional[int]      # floor(B_conjunto - a*)
    aceleradas: List[int]                 # etapas aceleradas con B_restante_exacto
    costo_aceleracion: int
    ahorro_exacto: int
    duracion_original: int
    duracion_final: int
    # Comparación contra usar el voraz en auditoría:
    hay_solucion_voraz: bool              # True si costo_voraz_auditoria <= B_conjunto
    B_restante_voraz: Optional[int]
    ahorro_con_voraz: Optional[int]       # ahorro DP con B - costo_voraz (si cabe)
    perdida_real: Optional[int]           # ahorro_exacto - ahorro_con_voraz (None si voraz excede B)
    cota_Hd: float                        # H(d)
    perdida_teorica_max: Optional[int]    # cota superior teórica de pérdida de ahorro
    tiempo_s: float                       # tiempo total del algoritmo exacto V2 (a* + DP)
    tabla_dp: Optional[List[List[int]]] = None
    instancia_p1: Optional[InstanciaAceleracion] = None
    opciones_auditoria: Optional[OpcionesAuditoria] = None


def _validar_costos_no_negativos(S: Sequence, a: Sequence[float]) -> None:
    """Valida que haya un costo a_k >= 0 por cada opción de auditoría."""
    if len(S) != len(a):
        raise ValueError("cantidad de costos (%d) distinta de opciones (%d)" % (len(a), len(S)))
    for k, x in enumerate(a, start=1):
        if isinstance(x, bool) or not isinstance(x, (int, float)) or x < 0:
            raise ValueError("opción %d: el costo debe ser >= 0 (recibido %r)" % (k, x))


def _presupuesto_entero_disponible(B_conjunto: int, costo_auditoria: float) -> int:
    """Presupuesto entero que sobra para la DP tras pagar la auditoría.

    Si los costos de auditoría son enteros, B - costo es entero; si hay decimales,
    se toma floor(B - costo) para garantizar costo_auditoria + costo_dp <= B.
    """
    sobrante = B_conjunto - costo_auditoria
    if sobrante < -1e-9:
        return -1
    return max(0, int(math.floor(sobrante + 1e-9)))


def resolver_variante2(
    inst_p1: InstanciaAceleracion,
    opciones: OpcionesAuditoria,
    B_conjunto: int,
) -> ResultadoVariante2:
    """Resuelve la Variante 2 (presupuesto conjunto) reutilizando V1 y Parte 1 sin tocarlas."""
    if isinstance(B_conjunto, bool) or not isinstance(B_conjunto, int) or B_conjunto < 0:
        raise ValueError("B_conjunto debe ser un entero >= 0, se recibió %r" % (B_conjunto,))

    inst_aud = opciones.instancia
    costos_aud = list(opciones.costos)
    _validar_costos_no_negativos(inst_aud.S, costos_aud)

    n = len(inst_p1.t)
    r = inst_aud.r
    q = len(costos_aud)
    dur_orig = sum(inst_p1.t)
    cota = cota_aproximacion(inst_aud.S)

    factible, sin_cubrir = verificar_factibilidad(r, inst_aud.S)
    if not factible:
        msg = "no hay solución: auditoría no factible (sin cubrir %s)" % sorted(sin_cubrir)
        return ResultadoVariante2(
            inst_p1.nombre, opciones.version, n, r, q, B_conjunto,
            False, False, msg, None, None, "", None, None, None,
            [], 0, 0, dur_orig, dur_orig, False, None, None, None, cota, None, 0.0,
            None, inst_p1, opciones,
        )

    # --- Medición del algoritmo exacto V2: 1) hallar a*, 2) DP con B - a* ---
    t0 = time.perf_counter()
    todos_cero = all(x == 0 for x in costos_aud)
    if todos_cero:
        j_dep = depurar(list(range(1, q + 1)), opciones).conservadas
        a_star = 0
        j_opt = j_dep
        metodo_a = "auditoría de costo cero"
    else:
        ref = optimo_de_referencia(r, inst_aud.S, costos_aud)
        if ref is None:
            raise ValueError(
                "%s: no se puede calcular a* exacto (q = %d > 12 y r = %d > 16)"
                % (inst_p1.nombre, q, r)
            )
        a_star, j_opt, metodo_a = ref

    if a_star > B_conjunto + 1e-9:
        tiempo = time.perf_counter() - t0
        j_v_raw, _, _ = voraz_ponderado(r, inst_aud.S, costos_aud)
        dep_v = depurar(j_v_raw, opciones)
        msg = "no hay solución: el costo mínimo de auditoría (a* = %g) supera el presupuesto B = %d" % (
            a_star, B_conjunto
        )
        return ResultadoVariante2(
            inst_p1.nombre, opciones.version, n, r, q, B_conjunto,
            True, False, msg, a_star, j_opt, metodo_a, dep_v.costo_real, dep_v.conservadas,
            None, [], 0, 0, dur_orig, dur_orig, False, None, None, None, cota, None, tiempo,
            None, inst_p1, opciones,
        )

    b_rem = _presupuesto_entero_disponible(B_conjunto, a_star)
    res_dp = resolver_dp(inst_p1.t, inst_p1.c, inst_p1.d, b_rem)
    tiempo = time.perf_counter() - t0

    # --- Comparación contra el voraz ponderado (fuera del tiempo exacto) ---
    if todos_cero:
        costo_voraz = 0
        j_voraz = depurar(list(range(1, q + 1)), opciones).conservadas
    else:
        j_v_raw, _, _ = voraz_ponderado(r, inst_aud.S, costos_aud)
        dep_v = depurar(j_v_raw, opciones)
        costo_voraz = dep_v.costo_real
        j_voraz = dep_v.conservadas

    # Cota superior teórica válida para Mochila 0/1:
    # El voraz gasta a lo sumo H(d) * a*. Si H(d) * a* <= B, el presupuesto residual
    # garantizado es B_min_voraz = floor(B - H(d) * a*), por lo que el ahorro con voraz
    # es al menos OPT_DP(B_min_voraz), y la pérdida nunca supera OPT_DP(B - a*) - OPT_DP(B_min_voraz).
    # En todo caso (incluso si H(d) * a* > B), se cumple 0 <= pérdida_real <= OPT_DP(B - a*).
    peor_gasto_voraz = cota * a_star
    if peor_gasto_voraz <= B_conjunto + 1e-9:
        b_min_voraz = _presupuesto_entero_disponible(B_conjunto, peor_gasto_voraz)
        ahorro_min_garantizado = resolver_dp(inst_p1.t, inst_p1.c, inst_p1.d, b_min_voraz)["ahorro"]
        perdida_teorica = res_dp["ahorro"] - ahorro_min_garantizado
    else:
        perdida_teorica = res_dp["ahorro"]

    if costo_voraz <= B_conjunto + 1e-9:
        b_rem_v = _presupuesto_entero_disponible(B_conjunto, costo_voraz)
        res_dp_v = resolver_dp(inst_p1.t, inst_p1.c, inst_p1.d, b_rem_v)
        ahorro_v = res_dp_v["ahorro"]
        perdida_real = res_dp["ahorro"] - ahorro_v
        hay_sol_voraz = True
    else:
        b_rem_v = None
        ahorro_v = None
        perdida_real = None
        hay_sol_voraz = False

    return ResultadoVariante2(
        nombre=inst_p1.nombre,
        version_auditoria=opciones.version,
        n=n,
        r=r,
        q=q,
        B_conjunto=B_conjunto,
        factible_auditoria=True,
        hay_solucion=True,
        motivo_sin_solucion="",
        a_estrella=a_star,
        J_optimo=j_opt,
        metodo_a_estrella=metodo_a,
        costo_voraz_auditoria=costo_voraz,
        J_voraz=j_voraz,
        B_restante_exacto=b_rem,
        aceleradas=res_dp["aceleradas"],
        costo_aceleracion=res_dp["costo"],
        ahorro_exacto=res_dp["ahorro"],
        duracion_original=dur_orig,
        duracion_final=res_dp["duracion_final"],
        hay_solucion_voraz=hay_sol_voraz,
        B_restante_voraz=b_rem_v,
        ahorro_con_voraz=ahorro_v,
        perdida_real=perdida_real,
        cota_Hd=cota,
        perdida_teorica_max=perdida_teorica,
        tiempo_s=tiempo,
        tabla_dp=res_dp["tabla"],
        instancia_p1=inst_p1,
        opciones_auditoria=opciones,
    )


# ---------------------------------------------------------------------------
# Bloque de costo (T(n, r, q, B) con operaciones elementales, OE)
#
# resolver_variante2(inst_p1, opciones, B_conjunto):
#   1. Validación y factibilidad de auditoría (`_validar_costos_no_negativos`,
#      `verificar_factibilidad`, `cota_aproximacion`) ............. O(q · r)
#   2. Cálculo exacto de a* (`optimo_de_referencia`):
#      - si q <= 12: fuerza bruta sobre subconjuntos .............. O(2^q · q · r)
#      - si q > 12 y r <= 16: DP sobre subconjuntos de categorías .. O(2^r · q)
#      Denotando T_a*(q, r) = O(min(2^q · q · r, 2^r · q)).
#   3. Verificación a* <= B y cálculo de B_restante = floor(B - a*) . O(1)
#   4. Programación dinámica de aceleración (`resolver_dp`) con
#      presupuesto B_restante <= B ................................. O(n · (B - a*)) = O(n · B)
#   5. Evaluación comparativa con voraz ponderado + DP residual .... O(q · r · min(q, r) + n · B)
#
# Costo total del algoritmo exacto de la Variante 2:
#   T(n, r, q, B) = O(T_a*(q, r) + n · (B - a*)) = O(2^r · q + n · B)  (o O(2^q · q · r + n · B) si q <= 12).
#   Espacio: O(2^r + n · (B - a*)) para las tablas de subconjuntos y de DP.
# ---------------------------------------------------------------------------