"""Variante 3: solución exacta por enumeración de subconjuntos (solo para n pequeño).

Se prueban los 2^n subconjuntos de etapas. De los que caben en el presupuesto se
queda el de menor duración; con la misma duración, el de menor costo; y si siguen
empatados, el primero que se encontró (los subconjuntos se recorren en un orden
fijo: el número k = 0, 1, ..., 2^n - 1, donde el bit i - 1 de k indica si la
etapa i se acelera).

Eficiencia: T(n, m) = O(2^n * (n + m)). Al final del archivo está la explicación.

Variables: n = número de etapas, m = número de aristas, B = presupuesto.
"""

from aceleracion.base.aceleracion import ErrorDeEntrada, validar_entrada

from .ruta import ruta_mas_larga

# Con n = 20 son cerca de un millón de subconjuntos (decenas de segundos en Python).
N_MAX_EXACTO = 20


def exacto(t, c, d, aristas, B):
    """Devuelve (aceleradas, duracion, costo) de una solución óptima.

    Lanza ErrorDeEntrada si la instancia no es válida, si el grafo tiene un ciclo o
    si n supera N_MAX_EXACTO.
    """
    validar_entrada(t, c, d, B)
    n = len(t)
    if n > N_MAX_EXACTO:
        raise ErrorDeEntrada("el exacto revisa 2^n subconjuntos y solo admite n <= %d (llegó n = %d)"
                             % (N_MAX_EXACTO, n))

    mejor = None  # (duracion, costo, k)
    for k in range(2 ** n):
        costo = 0
        duraciones = list(t)
        for i in range(n):
            if (k >> i) & 1:
                costo += c[i]
                duraciones[i] -= d[i]
        if costo > B:
            continue
        duracion = ruta_mas_larga(duraciones, aristas)[0]
        if mejor is None or duracion < mejor[0] or (duracion == mejor[0] and costo < mejor[1]):
            mejor = (duracion, costo, k)

    duracion, costo, k = mejor  # k = 0 (no acelerar nada) siempre cabe
    aceleradas = [i + 1 for i in range(n) if (k >> i) & 1]
    return aceleradas, duracion, costo


# =============================================================================
# COSTO DE LA ENUMERACIÓN
# n = etapas, m = aristas.
#
# exacto -> T(n, m) = O(2^n · (n + m))
#   Por qué: el ciclo externo recorre los 2^n subconjuntos. En cada uno se arma la
#   lista de duraciones y se suma el costo (copiar t y revisar n bits: n) y, solo si
#   cabe en el presupuesto, se calcula la ruta más larga (n + m). En el peor caso
#   caben todos (B >= suma de c) y el costo es Θ(2^n · (n + m)); en el mejor solo cabe
#   no acelerar nada y queda Θ(2^n · n). Validar (n) y armar la respuesta (n) no
#   cambian el orden. (Los desplazamientos de bits se cuentan como operación constante
#   porque n <= N_MAX_EXACTO.)
#
# Memoria: Θ(n + m); no se guardan los subconjuntos, solo el mejor.
# =============================================================================
