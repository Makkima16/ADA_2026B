"""Orden topológico y ruta más larga en un grafo acíclico dirigido (DAG).

Las etapas son los vértices 1..n y cada arista (u, v) indica que u precede a v.
La duración del flujo es la de la ruta más larga: la suma de las duraciones de
las etapas de la ruta que más tarda (ruta crítica).

Eficiencia: T(n, m) = O(n + m). Al final del archivo está la explicación.

Variables: n = número de etapas, m = número de aristas.
"""

from aceleracion.base.aceleracion import ErrorDeEntrada


class ErrorDeCiclo(ErrorDeEntrada):
    """El grafo tiene un ciclo; `ciclo` guarda sus etapas en el orden de las aristas."""

    def __init__(self, ciclo):
        self.ciclo = ciclo
        recorrido = " -> ".join(str(v) for v in ciclo + ciclo[:1])
        super().__init__("el grafo tiene un ciclo: %s" % recorrido)


def listas_de_vecinos(n, aristas):
    """Devuelve (sucesores, predecesores) de cada etapa; la posición 0 no se usa."""
    sucesores = [[] for _ in range(n + 1)]
    predecesores = [[] for _ in range(n + 1)]
    for u, v in aristas:
        if not (1 <= u <= n and 1 <= v <= n):
            raise ErrorDeEntrada("la arista (%s, %s) usa una etapa fuera de 1..%d" % (u, v, n))
        sucesores[u].append(v)
        predecesores[v].append(u)
    return sucesores, predecesores


def _buscar_ciclo(predecesores, sin_ordenar):
    """Halla un ciclo entre las etapas que no se pudieron ordenar.

    Cada una conserva al menos un predecesor sin ordenar, así que retroceder de
    predecesor en predecesor tiene que repetir una etapa.
    """
    v = sin_ordenar.index(True)
    posicion = {}
    camino = []
    while v not in posicion:
        posicion[v] = len(camino)
        camino.append(v)
        v = next(u for u in predecesores[v] if sin_ordenar[u])
    ciclo = camino[posicion[v]:]
    ciclo.reverse()  # se recorrió hacia atrás
    return ciclo


def _ordenar(sucesores, predecesores):
    """Algoritmo de Kahn: se saca cada etapa cuando ya salieron todos sus predecesores."""
    n = len(sucesores) - 1
    pendientes = [len(p) for p in predecesores]  # predecesores que faltan por salir
    orden = [v for v in range(1, n + 1) if pendientes[v] == 0]
    siguiente = 0
    while siguiente < len(orden):
        u = orden[siguiente]
        siguiente += 1
        for v in sucesores[u]:
            pendientes[v] -= 1
            if pendientes[v] == 0:
                orden.append(v)
    if len(orden) < n:
        sin_ordenar = [v > 0 and pendientes[v] > 0 for v in range(n + 1)]
        raise ErrorDeCiclo(_buscar_ciclo(predecesores, sin_ordenar))
    return orden


def orden_topologico(n, aristas):
    """Etapas en un orden donde cada una va después de todas las que la preceden.

    Lanza ErrorDeCiclo si el grafo tiene un ciclo.
    """
    sucesores, predecesores = listas_de_vecinos(n, aristas)
    return _ordenar(sucesores, predecesores)


def ruta_mas_larga(duraciones, aristas):
    """Devuelve (longitud, camino) de la ruta más larga; duraciones[i - 1] es la de la etapa i.

    El camino va de una etapa sin predecesores a una sin sucesores. Si hay varias
    rutas críticas devuelve la lexicográficamente menor: la de menor primera etapa y,
    si coinciden, la de menor segunda etapa, y así sucesivamente.
    Con n = 0 devuelve (0, []). Las duraciones deben ser no negativas.
    """
    n = len(duraciones)
    sucesores, predecesores = listas_de_vecinos(n, aristas)
    orden = _ordenar(sucesores, predecesores)
    if n == 0:
        return 0, []

    cola = [0] * (n + 1)       # cola[v] = longitud de la ruta más larga que empieza en v
    siguiente = [0] * (n + 1)  # etapa que sigue a v en esa ruta; 0 si v la termina
    for v in reversed(orden):
        mejor = 0
        for u in sucesores[v]:
            if mejor == 0 or cola[u] > cola[mejor] or (cola[u] == cola[mejor] and u < mejor):
                mejor = u
        siguiente[v] = mejor
        cola[v] = duraciones[v - 1] + cola[mejor]  # cola[0] = 0

    primera = 0
    for v in range(1, n + 1):
        if not predecesores[v] and (primera == 0 or cola[v] > cola[primera]):
            primera = v

    camino = []
    v = primera
    while v != 0:
        camino.append(v)
        v = siguiente[v]
    return cola[primera], camino


# =============================================================================
# COSTO DE LA RUTA MÁS LARGA
# n = etapas, m = aristas.
#
# listas_de_vecinos -> Θ(n + m)
#   Por qué: crea dos listas de n+1 posiciones y recorre cada arista una vez.
#
# _ordenar (Kahn) -> Θ(n + m)
#   Por qué: contar predecesores y hallar las etapas iniciales cuesta n. El while saca
#   cada etapa a lo sumo una vez (n vueltas en total) y el for interno recorre solo las
#   aristas que salen de ella, así que sumando todas las vueltas el for da m vueltas, no
#   n·m. Si hay ciclo, _buscar_ciclo agrega O(n + m): no repite etapas y revisa cada
#   lista de predecesores una sola vez.
#
# ruta_mas_larga -> T(n, m) = Θ(n + m)
#   Por qué: vecinos (n + m) + orden (n + m) + programación dinámica sobre el orden al
#   revés (una vuelta por etapa y, en total, una por arista) + buscar la etapa inicial (n)
#   + reconstruir el camino (a lo sumo n). Se calcula desde el final hacia el inicio para
#   poder armar el camino hacia adelante, eligiendo en cada paso el menor índice: eso es
#   lo que da la ruta lexicográficamente menor sin comparar rutas completas.
#
# Memoria: Θ(n + m).
# =============================================================================
