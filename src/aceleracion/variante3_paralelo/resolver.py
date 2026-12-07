"""Resuelve un caso de la Variante 3: exacto (si n lo permite) y heurística.

Costo: el de ambos algoritmos; las comprobaciones agregan O(n + m).
"""

import time
from dataclasses import dataclass
from typing import List, Optional

from .exacto import N_MAX_EXACTO, exacto
from .heuristica import Paso, heuristica
from .lectura import InstanciaDAG
from .ruta import ruta_mas_larga


@dataclass(frozen=True)
class Solucion:
    aceleradas: List[int]          # A, numeradas desde 1
    duracion: int
    costo: int
    ahorro: int                    # duración original - duración final
    ruta_critica: List[int]        # una ruta crítica con A acelerado
    tiempo_s: float
    valida: bool                   # comprobación de presupuesto, costo y duración


@dataclass(frozen=True)
class ResultadoCaso:
    nombre: str
    n: int
    m: int
    B: int
    duracion_original: int
    ruta_original: List[int]
    exacto: Optional[Solucion]     # None si n > N_MAX_EXACTO
    heuristica: Solucion
    pasos: List[Paso]
    instancia: InstanciaDAG


def _solucion(inst, original, aceleradas, duracion, costo, tiempo_s):
    """Recalcula costo y duración a partir de A y arma la solución."""
    duraciones = list(inst.t)
    for i in aceleradas:
        duraciones[i - 1] -= inst.d[i - 1]
    duracion_real, ruta = ruta_mas_larga(duraciones, inst.aristas)
    costo_real = sum(inst.c[i - 1] for i in aceleradas)
    valida = (len(set(aceleradas)) == len(aceleradas) and costo_real == costo
              and costo_real <= inst.B and duracion_real == duracion)
    return Solucion(aceleradas, duracion, costo, original - duracion, ruta, tiempo_s, valida)


def resolver_caso(inst: InstanciaDAG) -> ResultadoCaso:
    """Corre los dos algoritmos sobre la instancia y mide cada uno por separado."""
    original, ruta_original = ruta_mas_larga(inst.t, inst.aristas)
    datos = (inst.t, inst.c, inst.d, inst.aristas, inst.B)

    inicio = time.perf_counter()
    aceleradas, duracion, costo, pasos = heuristica(*datos)
    tiempo = time.perf_counter() - inicio
    aproximada = _solucion(inst, original, aceleradas, duracion, costo, tiempo)

    optima = None
    if len(inst.t) <= N_MAX_EXACTO:
        inicio = time.perf_counter()
        aceleradas, duracion, costo = exacto(*datos)
        tiempo = time.perf_counter() - inicio
        optima = _solucion(inst, original, aceleradas, duracion, costo, tiempo)

    return ResultadoCaso(inst.nombre, len(inst.t), len(inst.aristas), inst.B, original,
                         ruta_original, optima, aproximada, pasos, inst)
