"""Búsqueda de instancias pequeñas donde la heurística de la Variante 3 no es óptima.

Para n = 1, 2, ... se generan instancias aleatorias con semilla fija, se comparan la
heurística y el exacto y, en el primer n donde fallan, se conserva la instancia más
simple hallada (menos aristas, menor presupuesto, valores más chicos).

Se buscan dos clases de contraejemplo:

* ``cualquiera``: basta con que la heurística termine con más duración que el óptimo.
* ``ramas``: además el grafo tiene al menos dos aristas y no es una sola cadena, y
  algún paso de la heurística gasta presupuesto sin bajar la duración (el fallo
  propio de tener varias rutas).

"La más simple" se refiere a las instancias muestreadas: no demuestra que no exista
otra más pequeña.

Comando: python3 src/aceleracion/variante3_paralelo/contraejemplo.py [--intentos N] [--semilla S]
"""

import argparse
import random
import sys
from pathlib import Path
from typing import Optional

if __package__ in (None, ""):  # ejecutado como archivo
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from aceleracion.variante3_paralelo.exacto import exacto
from aceleracion.variante3_paralelo.heuristica import heuristica
from aceleracion.variante3_paralelo.lectura import InstanciaDAG
from aceleracion.variante3_paralelo.resolver import resolver_caso
from aceleracion.variante3_paralelo.traza import formatear_resultado

SEMILLA = 2026
INTENTOS_POR_N = 20000
N_MAX_BUSQUEDA = 8
CLASES = ("cualquiera", "ramas")


def instancia_aleatoria(azar, n):
    """Instancia pequeña; las aristas van de menor a mayor índice, así no hay ciclos."""
    densidad = azar.choice((0.2, 0.4, 0.6))
    aristas = [(u, v) for u in range(1, n + 1) for v in range(u + 1, n + 1)
               if azar.random() < densidad]
    t = [azar.randint(1, 9) for _ in range(n)]
    c = [azar.randint(1, 5) for _ in range(n)]
    d = [azar.randint(1, ti) for ti in t]
    B = azar.randint(1, 10)
    return InstanciaDAG("contraejemplo", t, c, d, B, aristas)


def es_cadena(n, aristas):
    return sorted(aristas) == [(i, i + 1) for i in range(1, n)]


def sirve(inst, clase):
    """¿La heurística falla en esta instancia de la forma que pide la clase?"""
    n = len(inst.t)
    if clase == "ramas" and (len(inst.aristas) < 2 or es_cadena(n, inst.aristas)):
        return False
    datos = (inst.t, inst.c, inst.d, inst.aristas, inst.B)
    _, duracion_h, _, pasos = heuristica(*datos)
    if clase == "ramas" and not any(p.duracion_despues == p.duracion_antes for p in pasos):
        return False
    return duracion_h > exacto(*datos)[1]


def _simplicidad(inst):
    return len(inst.aristas), inst.B, sum(inst.t) + sum(inst.c) + sum(inst.d)


def buscar(clase="cualquiera", semilla=SEMILLA, intentos=INTENTOS_POR_N) -> Optional[InstanciaDAG]:
    """La instancia más simple hallada en el menor n donde aparece; None si no aparece."""
    if clase not in CLASES:
        raise ValueError("la clase debe ser una de %s" % (CLASES,))
    azar = random.Random(semilla)
    for n in range(1, N_MAX_BUSQUEDA + 1):
        mejor = None
        for _ in range(intentos):
            inst = instancia_aleatoria(azar, n)
            if mejor is not None and _simplicidad(inst) >= _simplicidad(mejor):
                continue
            if sirve(inst, clase):
                mejor = inst
        if mejor is not None:
            mejor.nombre = "contraejemplo_%s_n%d" % (clase, n)
            return mejor
    return None


def describir(inst) -> str:
    """Datos de la instancia seguidos de la evidencia habitual (resultado y traza)."""
    lineas = ["Etapa   t   c   d"]
    lineas += ["%5d %3d %3d %3d" % (i, inst.t[i - 1], inst.c[i - 1], inst.d[i - 1])
               for i in range(1, len(inst.t) + 1)]
    aristas = ", ".join("%d -> %d" % a for a in inst.aristas) or "(ninguna)"
    lineas.append("Aristas: %s" % aristas)
    return "\n".join(lineas) + "\n\n" + formatear_resultado(resolver_caso(inst))


def main():
    argumentos = argparse.ArgumentParser(description="Contraejemplos de la heurística de la Variante 3.")
    argumentos.add_argument("--intentos", type=int, default=INTENTOS_POR_N, help="instancias por cada n")
    argumentos.add_argument("--semilla", type=int, default=SEMILLA)
    opciones = argumentos.parse_args()
    for clase in CLASES:
        inst = buscar(clase, opciones.semilla, opciones.intentos)
        print("=" * 70)
        print("Clase: %s (semilla %d, %d intentos por n)" % (clase, opciones.semilla, opciones.intentos))
        print(describir(inst) if inst else "No se halló ningún contraejemplo con n <= %d" % N_MAX_BUSQUEDA)


if __name__ == "__main__":
    main()
