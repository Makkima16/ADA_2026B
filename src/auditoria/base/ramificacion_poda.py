"""Costo mínimo exacto de auditoría por ramificación y poda.

Lo usa la Variante 2 para calcular a* cuando la instancia no cabe en los otros dos métodos exactos (más de 12 opciones y
más de 16 categorías). No reemplaza a `verificacion_exacta`.

Idea. Se parte sin nada auditado. En cada paso se toma la categoría pendiente que menos opciones pueden cubrir y se
prueba, una por una, cada opción que la cubre (ramificación): toda solución usa alguna de ellas, así que no se pierde
ninguna. Después de probar una opción se excluye de las ramas siguientes, para no repetir conjuntos.

Poda. Una rama se abandona si lo ya gastado más una cota inferior de lo que falta no mejora la mejor solución hallada.
La cota inferior reparte el costo de cada opción entre las categorías pendientes que cubre: cubrir la categoría c cuesta
al menos el menor a_j / (categorías pendientes de S_j) entre las opciones que la cubren. La suma sobre las categorías
pendientes nunca supera el costo real de completar la cobertura, así que la poda no elimina el óptimo.

El resultado es exacto. El tiempo es exponencial en el peor caso (el problema es NP-difícil); por eso hay un límite de
nodos: si se alcanza, se lanza un error en vez de devolver una solución sin demostrar que es óptima.
"""

from typing import List, Sequence, Set, Tuple

from .auditoria import verificar_factibilidad

LIMITE_NODOS = 1_000_000
METODO_RAMIFICACION = "ramificación y poda"


def minimo_por_ramificacion(r: int, S: Sequence[Set[int]], costos: Sequence[float],
                            limite_nodos: int = LIMITE_NODOS) -> Tuple[float, List[int]]:
    """(costo mínimo, J) con costos a_j > 0. J queda en el orden en que se eligió.

    Lanza ValueError si la instancia no es factible o si se supera `limite_nodos`.
    """
    factible, sin_cubrir = verificar_factibilidad(r, S)
    if not factible:
        raise ValueError("instancia no factible: nadie cubre las categorías %s" % sorted(sin_cubrir))

    mejor_costo = float("inf")
    mejor_J: List[int] = []
    elegidas: List[int] = []
    nodos = 0

    def explorar(pendientes: Set[int], disponibles: List[int], costo: float) -> None:
        nonlocal mejor_costo, mejor_J, nodos
        nodos += 1
        if nodos > limite_nodos:
            raise ValueError("ramificación y poda: se superó el límite de %d nodos sin demostrar el óptimo" % limite_nodos)
        if not pendientes:
            if costo < mejor_costo:
                mejor_costo, mejor_J = costo, list(elegidas)
            return

        # Por cada categoría pendiente: opciones que la cubren y menor costo repartido.
        cubren = {c: [] for c in pendientes}
        reparto = {c: float("inf") for c in pendientes}
        for j in disponibles:
            nuevas = S[j] & pendientes
            if not nuevas:
                continue
            parte = costos[j] / len(nuevas)
            for c in nuevas:
                cubren[c].append((parte, j))
                reparto[c] = min(reparto[c], parte)

        # Si alguna categoría ya no tiene opciones, su reparto es infinito y la rama se poda.
        if costo + sum(reparto.values()) >= mejor_costo - 1e-9:
            return

        categoria = min(pendientes, key=lambda c: (len(cubren[c]), c))
        restantes = list(disponibles)
        for _, j in sorted(cubren[categoria]):
            restantes.remove(j)
            elegidas.append(j + 1)
            explorar(pendientes - S[j], restantes, costo + costos[j])
            elegidas.pop()

    explorar(set(range(1, r + 1)), list(range(len(S))), 0)
    return mejor_costo, mejor_J


# ---------------------------------------------------------------------------
# Bloque de costo (q opciones, r categorías)
#
# minimo_por_ramificacion(r, S, costos):
#   Verificar factibilidad .......................................... O(q · r)
#   Trabajo por nodo:
#     recorrer las q opciones e intersecar cada S_j con las pendientes
#     (a lo sumo r categorías) ...................................... O(q · r)
#     sumar el reparto y elegir la categoría ........................ O(r)
#     ordenar las opciones que cubren la categoría .................. O(q · log q)
#   Número de nodos: cada nodo corresponde a un conjunto distinto de
#   opciones elegidas (una opción ya probada se excluye de las ramas
#   hermanas), así que hay a lo sumo 2^q nodos.
#
#   Peor caso: T(q, r) = O(2^q · q · (r + log q)). La poda reduce los nodos
#   visitados en la práctica, pero no cambia el peor caso.
#   Con el límite de nodos L, el tiempo queda acotado por O(L · q · (r + log q)).
#   Espacio: la recursión baja a lo sumo min(q, r) niveles (cada nivel cubre
#   al menos una categoría nueva) y cada nivel guarda O(q · r).
# ---------------------------------------------------------------------------
