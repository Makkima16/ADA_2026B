"""Generador de DAG aleatorio para la Variante 3 (etapas en paralelo).

Un DAG (grafo acíclico dirigido) une las n etapas con flechas de precedencia:
la arista (u, v) significa «la etapa u debe terminar antes de que empiece v».

Notación del proyecto:
    n      número de etapas, numeradas 1..n (igual que en aceleracion)
    m      número de aristas del DAG
    flujo  campo del caso: lista de {"origen": "E01", "destino": "E02"}

Dos representaciones, y solo `a_flujo` / `desde_flujo` pasan de una a otra:
    * interna:  lista de tuplas (origen, destino) con enteros 1..n
    * del caso: lista de diccionarios con ids de texto "E01", "E02", ...

Las funciones devuelven datos puros; no leen archivos ni imprimen.
Mismos parámetros + misma semilla = mismo DAG (reproducible).

Cómo se garantiza que NO hay ciclos: se baraja una permutación de las etiquetas
(un orden oculto) y solo se permiten aristas que van de una posición anterior a
una posterior de ese orden. Un ciclo exigiría volver hacia atrás en el orden,
y eso nunca se genera. Las etiquetas están barajadas a propósito: así la
arista (5, 2) es posible y quien consuma el DAG no puede suponer que el orden
natural 1..n ya es un orden topológico.
"""

import random

PREFIJO_ID = "E"      # ids de etapa del caso de la profesora: E01, E02, ...


def _validar_n(n):
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("n debe ser un entero >= 1, se recibió %r" % (n,))


def _etiquetas_barajadas(n, rng):
    """Permutación de 1..n: define el orden topológico oculto del DAG."""
    etiquetas = list(range(1, n + 1))
    rng.shuffle(etiquetas)
    return etiquetas


def generar_dag(n, densidad=0.3, semilla=42):
    """DAG aleatorio: cada par posible es arista con probabilidad `densidad`.

    densidad = 0 -> sin aristas (todas las etapas en paralelo).
    densidad = 1 -> todas las n(n-1)/2 aristas posibles (orden total).
    Devuelve la lista de aristas (origen, destino) con enteros 1..n.

    T(n) = O(n^2): se examinan los n(n-1)/2 pares posibles, con trabajo
    constante por par. Espacio O(n + m).
    """
    _validar_n(n)
    if isinstance(densidad, bool) or not isinstance(densidad, (int, float)) \
            or not 0.0 <= densidad <= 1.0:
        raise ValueError("densidad debe estar en [0, 1], se recibió %r" % (densidad,))

    rng = random.Random(semilla)
    etiquetas = _etiquetas_barajadas(n, rng)
    aristas = []
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < densidad:
                aristas.append((etiquetas[i], etiquetas[j]))
    return aristas


def generar_dag_con_m(n, m, semilla=42):
    """DAG aleatorio con EXACTAMENTE m aristas (para barrer m en los experimentos).

    Requiere 0 <= m <= n(n-1)/2. Devuelve la lista de aristas (origen, destino).

    T(n) = O(n^2): se construye la lista de los n(n-1)/2 pares posibles y se
    sortean m de ellos sin repetir.
    """
    _validar_n(n)
    maximo = n * (n - 1) // 2
    if isinstance(m, bool) or not isinstance(m, int) or not 0 <= m <= maximo:
        raise ValueError("m debe ser un entero en [0, %d], se recibió %r" % (maximo, m))

    rng = random.Random(semilla)
    etiquetas = _etiquetas_barajadas(n, rng)
    pares = [(i, j) for i in range(n) for j in range(i + 1, n)]
    elegidos = rng.sample(pares, m)
    return [(etiquetas[i], etiquetas[j]) for i, j in elegidos]


def densidad_real(n, aristas):
    """Fracción de pares posibles que quedaron como arista: m / (n(n-1)/2).

    Con n = 1 no hay pares posibles y devuelve 0.0. T = O(1).
    """
    maximo = n * (n - 1) // 2
    return len(aristas) / maximo if maximo else 0.0


def id_etapa(i):
    """Número de etapa -> id del caso: 1 -> 'E01', 12 -> 'E12', 105 -> 'E105'. O(1)."""
    return "%s%02d" % (PREFIJO_ID, i)


def numero_etapa(id_texto):
    """Id del caso -> número de etapa: 'E01' -> 1. Lanza ValueError si no es un id válido. O(1)."""
    if (not isinstance(id_texto, str) or not id_texto.startswith(PREFIJO_ID)
            or not id_texto[len(PREFIJO_ID):].isdigit()):
        raise ValueError("id de etapa inválido: %r (se esperaba algo como 'E01')" % (id_texto,))
    return int(id_texto[len(PREFIJO_ID):])


def a_flujo(aristas):
    """Aristas internas (u, v) -> campo `flujo` del caso: [{"origen": "E01", "destino": "E02"}, ...].

    ÚNICO punto que depende del formato de salida de la profesora. Si el formato
    cambia, se modifica SOLO esta función (y su inversa `desde_flujo`), nunca los
    algoritmos. T(m) = O(m).
    """
    return [{"origen": id_etapa(u), "destino": id_etapa(v)} for u, v in aristas]


def desde_flujo(flujo):
    """Inversa de `a_flujo`: campo `flujo` del caso -> aristas (u, v) con enteros.

    Valida que cada arista sea un diccionario con 'origen' y 'destino'. T(m) = O(m).
    """
    aristas = []
    for k, arista in enumerate(flujo, start=1):
        if not isinstance(arista, dict) or "origen" not in arista or "destino" not in arista:
            raise ValueError("flujo, arista %d: debe tener 'origen' y 'destino' (recibido %r)"
                             % (k, arista))
        aristas.append((numero_etapa(arista["origen"]), numero_etapa(arista["destino"])))
    return aristas


# ---------------------------------------------------------------------------
# Bloque de costo (T(n) con operaciones elementales, OE)
#
# generar_dag(n, densidad, semilla), con P = n(n-1)/2 pares posibles:
#   - validaciones (isinstance, comparaciones, rango de densidad) ..... ~8 OE
#   - Random(semilla) ................................................. 1 llamada
#   - list(range(1, n+1)) y shuffle ................................... ~2n OE
#   - bucle externo: n iteraciones; bucle interno: sumando todas las
#     iteraciones del externo se ejecuta P veces en total
#       por cada par:  random() (1 llamada) + comparación (1)        =  2 OE
#       si es arista (a lo sumo en los P pares):
#         2 accesos a etiquetas + 1 tupla + 1 append                 <= 4 OE
#   T(n) <= 8 + 1 + 2n + n + P * (2 + 4) = 3n + 9 + 3n(n-1)
#        = 3n^2 + 9  ->  T(n) = O(n^2).
#   Espacio: la lista de etiquetas (n) y las m aristas -> O(n + m).
#
# generar_dag_con_m(n, m, semilla):
#   - construir `pares` con la lista por comprensión: P iteraciones, cada una
#     con 1 tupla + 1 append .......................................... ~2P OE
#   - rng.sample(pares, m): sortea m de P elementos sin repetir ....... O(P)
#   - armar la lista de salida: m iteraciones con 2 accesos + 1 tupla . ~3m OE
#   T(n) = O(n^2) + O(m) = O(n^2), porque m <= P.
#
# densidad_real: 1 len, 2 multiplicaciones/divisiones, 1 comparación -> O(1).
# id_etapa y numero_etapa: un formato / un int() sobre texto corto   -> O(1).
# a_flujo y desde_flujo: m iteraciones con trabajo constante cada una -> O(m).
# ---------------------------------------------------------------------------