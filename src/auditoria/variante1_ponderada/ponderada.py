"""Variante 1 — Auditoría ponderada por costo (Set Cover ponderado).  [Integrante 3]

Notación del proyecto:
    n   número de interacciones
    r   número de categorías de riesgo, U = {1, ..., r}
    S_j subconjunto de categorías que cubre la interacción j (j = 1, ..., n)
    a_j costo de auditar la interacción j (a_j > 0)
    J   conjunto de interacciones auditadas

Problema: elegir J con unión de los S_j (j en J) = U que minimice sum_{j en J} a_j.
Si todos los a_j valen 1 queda exactamente la Parte 2, así que la variante es
NP-difícil (generaliza Set Cover; la reducción está en el informe).

Algoritmo: voraz de Chvátal (1979). En cada paso elige la interacción de menor
costo por categoría nueva, a_j / |S_j ∩ faltan|, ignorando las que no aportan
nada nuevo. Garantía: costo(voraz) <= H(d)·OPT, con d = máx |S_j|.

Convención (la misma de `auditoria.py`): la instancia se recibe como `r`, una
lista `S` de n conjuntos y una lista `a` de n costos; la interacción j es
`S[j - 1]` con costo `a[j - 1]`. Las funciones devuelven datos puros: no leen
archivos ni imprimen (la lectura de costos vive en `lectura_ponderada.py` y la
traza en `traza_ponderada.py`).

Anotación de costos (al final de cada línea), igual que en `auditoria.py`:
    C (k)   línea de costo constante, con k operaciones elementales.
    O(...)  costo asintótico de la línea o de la función.
Las operaciones sobre conjuntos de a lo sumo r elementos cuestan O(r); len() es O(1).
"""

import os
from dataclasses import dataclass, replace
from typing import List, Sequence, Set, Tuple

from auditoria.base.auditoria import N_MAX_FUERZA_BRUTA, cubre_todo, verificar_factibilidad


@dataclass(frozen=True)
class PasoPonderado:
    """Un paso del voraz ponderado: qué se eligió, cuánto costó y cómo quedó la cobertura."""

    j: int                      # interacción elegida (1..n)
    costo: float                # a_j
    nuevas: frozenset           # categorías nuevas que cubrió
    costo_por_categoria: float  # a_j / |nuevas|, el criterio de elección
    acumulado: float            # costo total después del paso
    faltan: frozenset           # categorías que todavía faltan después del paso


def validar_costos(S: Sequence[Set[int]], a: Sequence[float]) -> None:
    """Restricción de la variante: un costo a_j > 0 por cada interacción.  O(n)."""
    if len(a) != len(S):                                          # C (3): dos len() y una comparación
        raise ValueError("hay %d costos para %d interacciones" % (len(a), len(S)))
    for j, aj in enumerate(a, start=1):                           # n+1 pruebas de ciclo -> O(n)
        if isinstance(aj, bool) or not isinstance(aj, (int, float)) or not aj > 0:   # n veces · C (5)
            raise ValueError("el costo de la interacción %d debe ser > 0 (recibido %r)" % (j, aj))


def voraz_ponderado(r: int, S: Sequence[Set[int]], a: Sequence[float]) -> Tuple[List[int], float, List[PasoPonderado]]:
    """Voraz ponderado: menor costo por categoría nueva en cada paso.

    Desempate fijo (reproducible): gana la de menor índice j (comparación '<' estricta).
    Devuelve (J en orden de elección, costo total, traza como lista de PasoPonderado).
    Lanza ValueError si la instancia no es factible o algún costo no es válido.

    T(n, r) = O(n·r·min(n, r)): a lo sumo min(n, r) pasos (cada paso cubre >= 1
    categoría nueva y una interacción ya elegida no vuelve a aportar nada) y cada
    paso revisa n interacciones calculando S_j ∩ faltan en O(r).
    """
    validar_costos(S, a)                                          # O(n)
    factible, sin_cubrir = verificar_factibilidad(r, S)           # O(n·r): factibilidad previa a todo
    if not factible:                                              # C (1)
        raise ValueError(
            "instancia no factible: nadie cubre las categorías %s" % sorted(sin_cubrir)
        )                                                         # C: solo si no es factible

    # Sustentación individual (Laura, G3): aquí se escoge con qué regla se elige
    # la siguiente interacción. Se pone con la variable REGLA_PONDERADA:
    # 0 = el voraz de siempre, 1 = intercambio, 2 = dos coberturas, 3 = dos mitades
    regla = regla_activa()
    NOTAS_REGLA.clear()
    if regla == 1:
        return regla1_intercambio(r, S, a)
    if regla == 2:
        return regla2_dos_coberturas(r, S, a)
    if regla == 3:
        return regla3_dos_mitades(r, S, a)
    return voraz_con(r, S, a, list(range(1, len(S) + 1)))     # el voraz normal, con todas


# ---------------------------------------------------------------------------
# Reglas de la sustentación individual
# ---------------------------------------------------------------------------

# aquí se va guardando lo que hace la regla, para mostrarlo en la traza
NOTAS_REGLA: List[str] = []


def regla_activa() -> int:
    """Lee la regla de la variable REGLA_PONDERADA. Si no está (o no es 1, 2 o 3) es 0."""
    valor = os.environ.get("REGLA_PONDERADA", "0").strip()
    if valor in ("1", "2", "3"):
        return int(valor)
    return 0


def nombre(j: int) -> str:
    return "E%02d" % j


def nombres(J) -> str:
    return ", ".join(nombre(j) for j in J)


def num(x) -> str:
    # para que los costos enteros salgan sin decimales
    if float(x).is_integer():
        return str(int(x))
    return "%.4f" % x


def voraz_con(r, S, a, ids):
    """El mismo voraz ponderado pero usando solo las interacciones de ids.

    Lo necesito para la regla 3 (correr en cada mitad). Los números de la
    traza quedan con el número original de la interacción, no el de la mitad.
    """
    S_parte = [S[j - 1] for j in ids]
    a_parte = [a[j - 1] for j in ids]
    faltan = set(range(1, r + 1))
    J = []
    traza = []
    acumulado = 0
    while faltan:
        paso = paso_ponderado(S_parte, a_parte, faltan, acumulado)
        paso = replace(paso, j=ids[paso.j - 1])    # paso.j viene contado dentro de la mitad
        acumulado = paso.acumulado
        J.append(paso.j)
        traza.append(paso)
    return J, acumulado, traza


def regla1_intercambio(r, S, a):
    """Regla 1: primero el voraz normal y después se prueba sacar una y meter otra.

    Si sigue cubriendo todas las categorías y el costo baja, se deja el cambio y
    se vuelve a intentar. Para cuando ya ningún cambio baja el costo.
    """
    n = len(S)
    J, costo, traza = voraz_con(r, S, a, list(range(1, n + 1)))
    NOTAS_REGLA.append("Regla 1 (intercambio): voraz original %s con costo %s" % (nombres(J), num(costo)))

    hubo_cambio = True
    while hubo_cambio:
        hubo_cambio = False
        for sale in list(J):
            for entra in range(1, n + 1):
                if entra in J:
                    continue
                if a[entra - 1] >= a[sale - 1]:     # si no es más barata no sirve
                    continue
                nuevo_J = [j for j in J if j != sale] + [entra]
                if cubre_todo(r, S, nuevo_J):
                    costo = costo - a[sale - 1] + a[entra - 1]
                    NOTAS_REGLA.append("  sale %s (costo %s), entra %s (costo %s): sigue cubriendo todo, costo %s"
                                       % (nombre(sale), num(a[sale - 1]), nombre(entra), num(a[entra - 1]), num(costo)))
                    J = nuevo_J
                    hubo_cambio = True
                    break
            if hubo_cambio:
                break     # se vuelve a empezar con el J nuevo

    if len(NOTAS_REGLA) == 1:
        NOTAS_REGLA.append("  ningún intercambio baja el costo")
    NOTAS_REGLA.append("Resultado de la regla 1: %s con costo %s" % (nombres(J), num(costo)))
    return J, costo, traza


def dos_mejores(S, a, faltan):
    """Las dos interacciones con menor costo por categoría nueva (si empatan, la de menor j)."""
    candidatas = []
    for j in range(1, len(S) + 1):
        nuevas = S[j - 1] & faltan
        if nuevas:
            candidatas.append((a[j - 1] / len(nuevas), j))
    candidatas.sort()
    return [j for _, j in candidatas[:2]]


def regla2_dos_coberturas(r, S, a):
    """Regla 2: se llevan dos coberturas al tiempo.

    En cada paso cada cobertura que no ha terminado propone sus dos mejores
    interacciones, y de todo lo que sale se quedan las dos que llevan menor costo
    por categoría cubierta. Al final se devuelve la cobertura más barata.
    Cada cobertura es una tupla (J, faltan, acumulado, traza).
    """
    coberturas = [([], set(range(1, r + 1)), 0, [])]

    def puntaje(cob):
        J, faltan, acumulado, _ = cob
        cubiertas = r - len(faltan)
        return (acumulado / cubiertas, acumulado, J)   # menor es mejor

    while any(faltan for _, faltan, _, _ in coberturas):
        opciones = []
        for J, faltan, acumulado, traza in coberturas:
            if not faltan:
                opciones.append((J, faltan, acumulado, traza))   # esta ya terminó, se queda igual
                continue
            for j in dos_mejores(S, a, faltan):
                nuevas = S[j - 1] & faltan
                paso = PasoPonderado(j, a[j - 1], frozenset(nuevas), a[j - 1] / len(nuevas),
                                     acumulado + a[j - 1], frozenset(faltan - nuevas))
                opciones.append((J + [j], faltan - nuevas, acumulado + a[j - 1], traza + [paso]))
        opciones.sort(key=puntaje)

        # me quedo con las dos mejores, sin repetir el mismo conjunto
        coberturas = []
        ya_estan = []
        for cob in opciones:
            if set(cob[0]) not in ya_estan:
                ya_estan.append(set(cob[0]))
                coberturas.append(cob)
            if len(coberturas) == 2:
                break

    for k, (J, _, acumulado, _) in enumerate(coberturas, start=1):
        NOTAS_REGLA.append("Regla 2 (dos coberturas): cobertura %d = %s con costo %s" % (k, nombres(J), num(acumulado)))
    J, _, acumulado, traza = min(coberturas, key=lambda cob: cob[2])
    NOTAS_REGLA.append("Resultado de la regla 2: la de menor costo, %s con costo %s" % (nombres(J), num(acumulado)))
    return J, acumulado, traza


def regla3_dos_mitades(r, S, a):
    """Regla 3: se parten las interacciones en dos mitades y el voraz corre en cada una.

    Solo cuenta la mitad que alcanza a cubrir todas las categorías, y se devuelve
    la más barata. Si ninguna cubre todo no hay respuesta con la regla, entonces
    se usa el voraz normal con todas (y queda escrito en la traza).
    """
    n = len(S)
    mitades = [list(range(1, n // 2 + 1)), list(range(n // 2 + 1, n + 1))]
    mejor = None    # (J, costo, traza, número de la mitad)

    for k, ids in enumerate(mitades, start=1):
        if ids:
            rango = "%s a %s" % (nombre(ids[0]), nombre(ids[-1]))
        else:
            rango = "vacía"
        cubiertas = set()
        for j in ids:
            cubiertas |= S[j - 1]
        if len(cubiertas) < r:
            NOTAS_REGLA.append("Regla 3 (dos mitades): mitad %d (%s) no cubre todas las categorías: no compite" % (k, rango))
            continue
        J, costo, traza = voraz_con(r, S, a, ids)
        NOTAS_REGLA.append("Regla 3 (dos mitades): mitad %d (%s) cubre todo: %s con costo %s" % (k, rango, nombres(J), num(costo)))
        if mejor is None or costo < mejor[1]:
            mejor = (J, costo, traza, k)

    if mejor is None:
        NOTAS_REGLA.append("Ninguna mitad cubre todo: se usa el voraz con las %d interacciones" % n)
        return voraz_con(r, S, a, list(range(1, n + 1)))
    NOTAS_REGLA.append("Resultado de la regla 3: la mitad %d, costo %s" % (mejor[3], num(mejor[1])))
    return mejor[0], mejor[1], mejor[2]


def paso_ponderado(S: Sequence[Set[int]], a: Sequence[float], faltan: Set[int], acumulado: float) -> PasoPonderado:
    """Un paso del voraz ponderado. Modifica `faltan`.

    Compara a_j / |nuevas_j| contra a_mejor / |nuevas_mejor| multiplicando en
    cruz (a_j·|nuevas_mejor| < a_mejor·|nuevas_j|), así no hay errores de
    redondeo cuando los costos son enteros.  T = O(n·r).
    """
    mejor_j, mejor_nuevas = 0, set()                              # C (2)
    for j, s in enumerate(S, start=1):                            # n+1 pruebas de ciclo -> O(n)
        nuevas = s & faltan                                       # n veces · O(r) -> O(n·r)
        if not nuevas:                                            # n veces · C (1): no aporta nada nuevo, se ignora
            continue
        if mejor_j == 0 or a[j - 1] * len(mejor_nuevas) < a[mejor_j - 1] * len(nuevas):   # n veces · C (8)
            mejor_j, mejor_nuevas = j, nuevas                     # C (2) cuando gana
    faltan -= mejor_nuevas                                        # O(r)
    aj = a[mejor_j - 1]                                           # C (2)
    return PasoPonderado(mejor_j, aj, frozenset(mejor_nuevas), aj / len(mejor_nuevas),
                         acumulado + aj, frozenset(faltan))       # O(r): construir los frozenset


def costo_de(a: Sequence[float], J: Sequence[int]) -> float:
    """Costo total de un conjunto de interacciones.  O(|J|)."""
    return sum(a[j - 1] for j in J)                               # |J| sumas


def fuerza_bruta_ponderada(r: int, S: Sequence[Set[int]], a: Sequence[float]) -> Tuple[float, List[int]]:
    """Óptimo exacto (costo mínimo) probando los 2^n subconjuntos. Solo n <= 12.

    Devuelve (costo óptimo, J óptimo). En un empate de costo se queda con el
    primero en orden de máscara.  T(n, r) = O(2^n · n · r).
    """
    n = len(S)                                                    # C (1)
    if n > N_MAX_FUERZA_BRUTA:                                    # C (1)
        raise ValueError(
            "fuerza bruta solo para verificar: n=%d > %d" % (n, N_MAX_FUERZA_BRUTA)
        )
    validar_costos(S, a)                                          # O(n)
    factible, sin_cubrir = verificar_factibilidad(r, S)           # O(n·r)
    if not factible:                                              # C (1)
        raise ValueError(
            "instancia no factible: nadie cubre las categorías %s" % sorted(sin_cubrir)
        )
    mejor_costo, mejor_J = None, None                             # C (2)
    for mascara in range(1, 1 << n):                              # 2^n - 1 subconjuntos no vacíos -> O(2^n)
        J = [j for j in range(1, n + 1) if mascara >> (j - 1) & 1]   # 2^n veces · O(n)
        if cubre_todo(r, S, J):                                   # 2^n veces · O(n·r) -> O(2^n·n·r)
            costo = costo_de(a, J)                                # O(n)
            if mejor_costo is None or costo < mejor_costo:        # C (3)
                mejor_costo, mejor_J = costo, J                   # C (2)
    return mejor_costo, mejor_J                                   # C (2)


# -----------------------------------------------------------------------------
# Costo de las reglas (n interacciones, r categorías)
#
# regla1_intercambio: el voraz cuesta O(n·r·min(n, r)) y luego cada vuelta prueba
#   hasta |J|·n parejas (sale, entra), y mirar si una pareja cubre todo es O(|J|·r).
#   Cada vez que se acepta un cambio el costo baja, entonces con costos enteros hay
#   a lo sumo sum(a_j) vueltas. Queda O(n·r·min(n, r) + V·|J|²·n·r), V <= sum(a_j),
#   o sea pseudo-polinomial (depende del valor de los costos).
#
# regla2_dos_coberturas: hay a lo sumo min(n, r) pasos y en cada uno las dos
#   coberturas buscan sus dos mejores en O(n·r) (más ordenar, O(n log n)).
#   Da O(n·r·min(n, r)), lo mismo que el voraz pero por 2.
#
# regla3_dos_mitades: ver si cada mitad cubre todo es O(n·r) y el voraz en una
#   mitad cuesta O((n/2)·r·min(n/2, r)). Las dos juntas: O(n·r·min(n, r)).
# -----------------------------------------------------------------------------
