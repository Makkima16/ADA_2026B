"""Variante 4: etapas en paralelo con ramas que se cruzan.

El problema es el mismo de la Variante 3 (un grafo sin ciclos; la duración es la de la
ruta más larga), así que el exacto y la heurística se reutilizan sin copiarlos. Lo que
agrega esta variante es mostrar qué pasa si se resuelve la mochila de la Parte 1 sobre
UNA sola ruta, como si el flujo fuera una cadena: la mochila es óptima para esa ruta,
pero las demás rutas no se acortan y el flujo completo puede durar más de lo que dice.

Cuando las ramas se cruzan, una etapa pertenece a varias rutas y el número de rutas
puede crecer de forma exponencial con n.

Eficiencia de la mochila sobre una ruta de k etapas: O(k * (B + log k) + n + m). Al final del
archivo está la explicación.

Variables: n = número de etapas, m = número de aristas, B = presupuesto, k = etapas de la ruta.
"""

import time
from dataclasses import dataclass
from typing import List, Optional

from aceleracion.base.aceleracion import ErrorDeEntrada, resolver as resolver_dp
from aceleracion.variante3_paralelo.lectura import InstanciaDAG
from aceleracion.variante3_paralelo.resolver import ResultadoCaso, resolver_caso
from aceleracion.variante3_paralelo.ruta import listas_de_vecinos, orden_topologico, ruta_mas_larga

# Con más rutas que estas no se listan en la evidencia (solo se informa cuántas son).
MAX_RUTAS_LISTADAS = 50


@dataclass(frozen=True)
class MochilaEnRuta:
    """La mochila de la Parte 1 resuelta solo sobre una ruta y medida en el flujo completo."""
    ruta: List[int]                  # etapas sobre las que se resolvió, numeradas desde 1
    aceleradas: List[int]
    costo: int
    duracion_ruta_antes: int         # suma de las duraciones de la ruta sin acelerar
    duracion_ruta_despues: int       # lo que "promete" la mochila
    duracion_flujo: int              # ruta más larga del flujo completo con esas etapas aceleradas
    ruta_critica_flujo: List[int]
    tiempo_s: float


@dataclass(frozen=True)
class ResultadoVariante4:
    base: ResultadoCaso              # exacto y heurística (Variante 3)
    sobre_ruta_original: MochilaEnRuta
    sobre_ruta_heuristica: Optional[MochilaEnRuta]   # None si la heurística termina en la misma ruta
    total_rutas: int
    rutas: Optional[List[List[int]]]                 # None si son más de MAX_RUTAS_LISTADAS


def duraciones_con(inst: InstanciaDAG, aceleradas) -> List[int]:
    """Duraciones de las etapas después de acelerar las indicadas."""
    duraciones = list(inst.t)
    for i in aceleradas:
        duraciones[i - 1] -= inst.d[i - 1]
    return duraciones


def mochila_sobre_ruta(inst: InstanciaDAG, ruta: List[int]) -> MochilaEnRuta:
    """Resuelve la mochila solo con las etapas de `ruta` y mide el resultado en todo el flujo.

    `ruta` debe seguir las aristas del grafo; si no, se lanza ErrorDeEntrada.
    """
    aristas = set(inst.aristas)
    if any(par not in aristas for par in zip(ruta, ruta[1:])):
        raise ErrorDeEntrada("la secuencia %s no es una ruta del grafo" % (ruta,))

    inicio = time.perf_counter()
    t = [inst.t[i - 1] for i in ruta]
    dp = resolver_dp(t, [inst.c[i - 1] for i in ruta], [inst.d[i - 1] for i in ruta], inst.B)
    aceleradas = sorted(ruta[k - 1] for k in dp["aceleradas"])   # de posición en la ruta a etapa
    duracion_flujo, ruta_critica = ruta_mas_larga(duraciones_con(inst, aceleradas), inst.aristas)
    tiempo = time.perf_counter() - inicio

    return MochilaEnRuta(list(ruta), aceleradas, dp["costo"], sum(t), dp["duracion_final"],
                         duracion_flujo, ruta_critica, tiempo)


def contar_rutas(n: int, aristas) -> int:
    """Número de rutas completas (de una etapa sin predecesores a una sin sucesores)."""
    sucesores, predecesores = listas_de_vecinos(n, aristas)
    desde = [0] * (n + 1)            # desde[v] = rutas que empiezan en v y llegan al final
    for v in reversed(orden_topologico(n, aristas)):
        desde[v] = sum(desde[u] for u in sucesores[v]) if sucesores[v] else 1
    return sum(desde[v] for v in range(1, n + 1) if not predecesores[v])


def listar_rutas(n: int, aristas) -> List[List[int]]:
    """Todas las rutas completas, en orden lexicográfico. Solo para grafos con pocas rutas."""
    sucesores, predecesores = listas_de_vecinos(n, aristas)
    rutas = []
    pila = [[v] for v in range(n, 0, -1) if not predecesores[v]]
    while pila:
        ruta = pila.pop()
        siguientes = sucesores[ruta[-1]]
        if not siguientes:
            rutas.append(ruta)
        for u in sorted(siguientes, reverse=True):
            pila.append(ruta + [u])
    return rutas


def resolver_variante4(inst: InstanciaDAG) -> ResultadoVariante4:
    """Exacto, heurística y la mochila sobre la ruta crítica original y la final de la heurística."""
    base = resolver_caso(inst)
    original = mochila_sobre_ruta(inst, base.ruta_original)
    final = base.heuristica.ruta_critica
    sobre_final = mochila_sobre_ruta(inst, final) if final != base.ruta_original else None
    total = contar_rutas(len(inst.t), inst.aristas)
    rutas = listar_rutas(len(inst.t), inst.aristas) if total <= MAX_RUTAS_LISTADAS else None
    return ResultadoVariante4(base, original, sobre_final, total, rutas)


# =============================================================================
# COSTO DE LA VARIANTE 4
# n = etapas, m = aristas, B = presupuesto, k = etapas de la ruta (k <= n), R = rutas completas.
#
# duraciones_con -> Θ(n)
#   Por qué: copiar las n duraciones y restar a lo sumo n reducciones.
#
# mochila_sobre_ruta -> T = Θ(k·(B+1) + n + m) + O(k log k)
#   Por qué: comprobar la ruta cuesta m (armar el conjunto de aristas) + k; la DP de la
#   Parte 1 sobre k etapas llena una tabla de (k+1)·(B+1) celdas, Θ(k·(B+1)); ordenar las
#   aceleradas cuesta O(k log k), que solo domina si B es menor que log k; y medir el flujo
#   completo es una ruta más larga, Θ(n + m). Sigue siendo pseudo-polinomial por B.
#
# contar_rutas -> Θ(n + m)
#   Por qué: un orden topológico y, al recorrerlo al revés, cada arista se suma una vez.
#
# listar_rutas -> O(R·n²)
#   Por qué: cada ruta tiene a lo sumo n etapas y, al extenderla, se copia la lista (n).
#   R puede ser exponencial en n, por eso solo se llama si R <= MAX_RUTAS_LISTADAS.
#
# resolver_variante4 -> O(2^n·(n + m) + n·B)
#   Por qué: lo domina el exacto de la Variante 3 (si n <= 20). Aparte, la heurística,
#   O(n·(n + m)), y hasta dos mochilas sobre una ruta, O(n·B + n + m) cada una.
#
# Memoria: Θ(k·(B+1) + n + m): la tabla de la mochila y las listas del grafo.
# =============================================================================
