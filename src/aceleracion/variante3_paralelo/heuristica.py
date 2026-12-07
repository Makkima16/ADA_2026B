"""Variante 3: heurística de mejor razón d_i / c_i sobre la ruta crítica.

En cada paso se calcula la ruta crítica con las duraciones actuales y, entre las
etapas de esa ruta que todavía no se aceleraron, reducen algo (d_i > 0) y caben en
el presupuesto restante, se acelera la de mayor razón d_i / c_i. Con c_i = 0 la
razón es infinita. Si dos razones empatan gana la de mayor d_i y, si también empatan,
la de menor índice. Se detiene cuando ninguna etapa de la ruta crítica sirve.

Si hay varias rutas críticas solo se mira una, la lexicográficamente menor (la que
entrega ruta_mas_larga), así que un paso puede gastar presupuesto sin bajar la duración. No tiene garantía de
aproximación.

Eficiencia: T(n, m) = O(n * (n + m)). Al final del archivo está la explicación.

Variables: n = número de etapas, m = número de aristas, B = presupuesto.
"""

from dataclasses import dataclass
from typing import List

from aceleracion.base.aceleracion import validar_entrada

from .ruta import ruta_mas_larga


@dataclass(frozen=True)
class Paso:
    """Una decisión de la heurística (para la traza)."""
    ruta: List[int]          # ruta crítica antes de acelerar
    duracion_antes: int
    candidatas: List[int]    # etapas de la ruta que servían y cabían
    etapa: int               # la elegida
    restante: int            # presupuesto que queda después de pagarla
    duracion_despues: int


def _mejor_razon(i, j, c, d):
    """¿La etapa i gana a la j? Mayor razón d / c; empate: mayor d; después, menor índice.

    Las razones se comparan sin dividir (multiplicando en cruz).
    """
    izquierda = d[i - 1] * c[j - 1]
    derecha = d[j - 1] * c[i - 1]
    if izquierda != derecha:
        return izquierda > derecha
    if d[i - 1] != d[j - 1]:
        return d[i - 1] > d[j - 1]
    return i < j


def heuristica(t, c, d, aristas, B):
    """Devuelve (aceleradas, duracion, costo, pasos); pasos es una lista de Paso.

    Lanza ErrorDeEntrada si la instancia no es válida o el grafo tiene un ciclo.
    """
    validar_entrada(t, c, d, B)
    n = len(t)
    duraciones = list(t)
    acelerada = [False] * (n + 1)
    restante = B
    pasos = []
    duracion, ruta = ruta_mas_larga(duraciones, aristas)
    while True:
        candidatas = [i for i in ruta
                      if not acelerada[i] and d[i - 1] > 0 and c[i - 1] <= restante]
        if not candidatas:
            break
        elegida = candidatas[0]
        for i in candidatas[1:]:
            if _mejor_razon(i, elegida, c, d):
                elegida = i
        acelerada[elegida] = True
        restante -= c[elegida - 1]
        duraciones[elegida - 1] -= d[elegida - 1]
        nueva_duracion, nueva_ruta = ruta_mas_larga(duraciones, aristas)
        pasos.append(Paso(ruta, duracion, candidatas, elegida, restante, nueva_duracion))
        duracion, ruta = nueva_duracion, nueva_ruta

    aceleradas = [i for i in range(1, n + 1) if acelerada[i]]
    return aceleradas, duracion, B - restante, pasos


# =============================================================================
# COSTO DE LA HEURÍSTICA
# n = etapas, m = aristas.
#
# _mejor_razon -> Θ(1)
#   Por qué: dos multiplicaciones y a lo sumo tres comparaciones (razón, d e índice).
#   Multiplicar en cruz evita dividir por cero y trabajar con decimales.
#
# heuristica -> T(n, m) = O(n · (n + m))
#   Por qué: cada vuelta del while acelera una etapa distinta, así que hay a lo sumo n
#   vueltas (más la última, que no halla candidatas). En cada vuelta se filtran las
#   etapas de la ruta (a lo sumo n), se elige la mejor (a lo sumo n) y se recalcula la
#   ruta más larga (n + m). El término por vuelta es O(n + m). En el mejor caso no hay
#   candidatas desde el inicio y cuesta Θ(n + m).
#
# Memoria: Θ(n²) en el peor caso, porque la traza guarda en cada paso la ruta y las
# candidatas (a lo sumo n cada una, n pasos). Sin la traza sería Θ(n + m).
# =============================================================================
