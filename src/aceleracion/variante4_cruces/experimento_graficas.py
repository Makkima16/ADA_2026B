#!/usr/bin/env python3
"""Mediciones y gráficas de la Variante 4 (ramas que se cruzan).

Uso (desde la raíz del proyecto):

    python3 src/aceleracion/variante4_cruces/experimento_graficas.py [--semilla S] [--salida CARPETA]
        [--mediciones CARPETA] [--rapido]

Los grafos son de dos ramas que se cruzan en cada nivel: una etapa inicial, `niveles` parejas de etapas en las que
cada una precede a las dos de la pareja siguiente, y una etapa final. Así n = 2·niveles + 2, m = 4·niveles y el
número de rutas es 2^niveles. Se mide (mediana de 7 corridas):

* el exacto contra 2^n·(n + m),
* la heurística contra n·(n + m),
* la mochila sobre la ruta crítica contra k·B + n + m (k = etapas de la ruta),

y, en instancias pequeñas, cuántas veces la heurística y la mochila sobre una sola ruta llegan al óptimo.
"""

import argparse
import random
import sys
from pathlib import Path
from typing import List, Sequence

SRC = Path(__file__).resolve().parents[2]
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import registro_mediciones                                                                   # noqa: E402
from aceleracion.variante3_paralelo.exacto import exacto                                     # noqa: E402
from aceleracion.variante3_paralelo.experimento_graficas import figura_trabajo, medir        # noqa: E402
from aceleracion.variante3_paralelo.heuristica import heuristica                             # noqa: E402
from aceleracion.variante3_paralelo.lectura import InstanciaDAG                              # noqa: E402
from aceleracion.variante3_paralelo.ruta import ruta_mas_larga                               # noqa: E402
from aceleracion.variante4_cruces.variante4 import mochila_sobre_ruta                        # noqa: E402

SALIDA = Path("pruebas/resultados_propios/parte4_graficas")
MEDICIONES = Path("resultados/mediciones")

SEMILLA = 2026
REPETICIONES = 7
NIVELES_EXACTO = (3, 4, 5, 6, 7, 8)             # n = 8, 10, ..., 18
NIVELES_GRANDES = (24, 49, 99, 199, 399)        # n = 50, 100, 200, 400, 800
NIVELES_COMPARACION = (2, 3, 4, 5, 6)           # n = 6, 8, ..., 14
INSTANCIAS_COMPARACION = 200
B_MOCHILA = 500


def grafo_con_cruces(niveles: int) -> List[tuple]:
    """Aristas del grafo de dos ramas que se cruzan en cada nivel (n = 2·niveles + 2)."""
    parejas = [(2 * k + 2, 2 * k + 3) for k in range(niveles)]
    aristas = [(1, v) for v in parejas[0]]
    for antes, despues in zip(parejas, parejas[1:]):
        aristas += [(u, v) for u in antes for v in despues]
    final = 2 * niveles + 2
    return aristas + [(u, final) for u in parejas[-1]]


def instancia(niveles: int, semilla: int, B: int = None) -> InstanciaDAG:
    """t_i en [5, 30], c_i en [1, 15], d_i en [1, t_i]; sin B se usa la mitad de la suma de los c_i."""
    rng = random.Random(semilla)
    n = 2 * niveles + 2
    t = [rng.randint(5, 30) for _ in range(n)]
    c = [rng.randint(1, 15) for _ in range(n)]
    d = [rng.randint(1, ti) for ti in t]
    return InstanciaDAG("cruces_n%d" % n, t, c, d, sum(c) // 2 if B is None else B, grafo_con_cruces(niveles))


def _fila(inst: InstanciaDAG, tiempo: float, trabajo: int, **extra) -> dict:
    n = len(inst.t)
    return dict({"n": n, "m": len(inst.aristas), "tamano": n, "tiempo_s": tiempo, "valor_teorico": trabajo,
                 "cociente": tiempo / trabajo}, **extra)


def tiempos_exacto(semilla: int, niveles: Sequence[int], repeticiones: int) -> List[dict]:
    filas = []
    for k in niveles:
        i = instancia(k, semilla + k)
        tiempo = medir(lambda: exacto(i.t, i.c, i.d, i.aristas, i.B), repeticiones)
        filas.append(_fila(i, tiempo, (2 ** len(i.t)) * (len(i.t) + len(i.aristas))))
        print("  exacto n = %d: %.6f s" % (len(i.t), tiempo), file=sys.stderr, flush=True)
    return filas


def tiempos_heuristica(semilla: int, niveles: Sequence[int], repeticiones: int) -> List[dict]:
    filas = []
    for k in niveles:
        i = instancia(k, semilla + k)
        pasos = len(heuristica(i.t, i.c, i.d, i.aristas, i.B)[3])
        tiempo = medir(lambda: heuristica(i.t, i.c, i.d, i.aristas, i.B), repeticiones)
        filas.append(_fila(i, tiempo, len(i.t) * (len(i.t) + len(i.aristas)), pasos=pasos))
        print("  heurística n = %d: %.6f s" % (len(i.t), tiempo), file=sys.stderr, flush=True)
    return filas


def tiempos_mochila(semilla: int, niveles: Sequence[int], repeticiones: int) -> List[dict]:
    filas = []
    for k in niveles:
        i = instancia(k, semilla + k, B_MOCHILA)
        ruta = ruta_mas_larga(i.t, i.aristas)[1]
        tiempo = medir(lambda: mochila_sobre_ruta(i, ruta), repeticiones)
        filas.append(_fila(i, tiempo, len(ruta) * i.B + len(i.t) + len(i.aristas), k=len(ruta), B=i.B))
        print("  mochila sobre una ruta n = %d: %.6f s" % (len(i.t), tiempo), file=sys.stderr, flush=True)
    return filas


def comparar(semilla: int, niveles: Sequence[int], cantidad: int) -> List[dict]:
    """Cuántas veces la heurística y la mochila sobre la ruta crítica igualan al óptimo, y su peor razón."""
    filas = []
    for k in niveles:
        razones_h, razones_m = [], []
        for x in range(cantidad):
            i = instancia(k, semilla + 1000 * k + x)
            optimo = exacto(i.t, i.c, i.d, i.aristas, i.B)[1]
            h = heuristica(i.t, i.c, i.d, i.aristas, i.B)[1]
            m = mochila_sobre_ruta(i, ruta_mas_larga(i.t, i.aristas)[1]).duracion_flujo
            if h < optimo or m < optimo:
                raise AssertionError("un método rápido mejora al exacto en niveles = %d, instancia %d" % (k, x))
            razones_h.append(h / optimo if optimo else 1.0)
            razones_m.append(m / optimo if optimo else 1.0)
        filas.append({
            "n": 2 * k + 2, "instancias": cantidad,
            "porcentaje_optimo": 100.0 * sum(r <= 1 + 1e-12 for r in razones_h) / cantidad,
            "razon_media": sum(razones_h) / cantidad, "razon_maxima": max(razones_h),
            "porcentaje_optimo_mochila": 100.0 * sum(r <= 1 + 1e-12 for r in razones_m) / cantidad,
            "razon_media_mochila": sum(razones_m) / cantidad, "razon_maxima_mochila": max(razones_m),
        })
        print("  comparación n = %d" % filas[-1]["n"], file=sys.stderr, flush=True)
    return filas


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Mediciones y gráficas de la Variante 4.")
    ap.add_argument("--semilla", type=int, default=SEMILLA)
    ap.add_argument("--salida", type=Path, default=SALIDA)
    ap.add_argument("--mediciones", type=Path, default=MEDICIONES)
    ap.add_argument("--rapido", action="store_true", help="tamaños reducidos, solo para probar el script")
    a = ap.parse_args(argv)

    chicos, grandes, comparacion = NIVELES_EXACTO, NIVELES_GRANDES, NIVELES_COMPARACION
    repeticiones, cantidad = REPETICIONES, INSTANCIAS_COMPARACION
    if a.rapido:
        chicos, grandes, comparacion, repeticiones, cantidad = (3, 4), (24, 49), (2, 3), 3, 10

    a.salida.mkdir(parents=True, exist_ok=True)
    experimentos = (
        ("v4_exacto", tiempos_exacto(a.semilla, chicos, repeticiones),
         "exacto frente a 2^n · (n + m)", "Trabajo teórico 2^n · (n + m)", "#2F6DB2"),
        ("v4_heuristica", tiempos_heuristica(a.semilla, grandes, repeticiones),
         "heurística frente a n · (n + m)", "Trabajo teórico n · (n + m)", "#3A7D44"),
        ("v4_mochila_ruta", tiempos_mochila(a.semilla, grandes, repeticiones),
         "mochila sobre una ruta frente a k · B + n + m", "Trabajo teórico k · B + n + m", "#D97706"),
    )
    for nombre, filas, titulo, eje, color in experimentos:
        registro_mediciones.guardar(a.mediciones, nombre + ".json",
                                    {"algoritmo": nombre, "semilla": a.semilla, "puntos": filas})
        figura_trabajo(filas, a.salida / ("figura_%s.svg" % nombre), "Variante 4: " + titulo,
                       "Mediana de %d corridas; dos ramas que se cruzan; ejes logarítmicos" % repeticiones, eje, color)
    registro_mediciones.guardar(a.mediciones, "v4_brecha.json", {
        "algoritmo": "exacto_vs_heuristica_y_mochila", "semilla": a.semilla,
        "puntos": comparar(a.semilla, comparacion, cantidad)})
    print("Listo: %s y %s" % (a.salida, a.mediciones), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
