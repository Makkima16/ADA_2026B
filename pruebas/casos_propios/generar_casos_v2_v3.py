#!/usr/bin/env python3
"""Casos propios de la Variante 2 (presupuesto conjunto) y de la Variante 3 (etapas en paralelo).  [Integrante 3]

Escribe, con semilla fija y en el mismo formato JSON de la profesora:

    pruebas/casos_propios/variante2/*.json   (con parametros.presupuesto_conjunto_aceleracion_y_auditoria)
    pruebas/casos_propios/variante3/*.json   (con flujo y parametros.presupuesto_aceleracion_B)

y un README.md en cada carpeta con lo que prueba cada caso y el resultado que da el código del
proyecto (calculado aquí mismo con las funciones públicas; no se escribe a mano).

    python3 pruebas/casos_propios/generar_casos_v2_v3.py

Para correrlos:

    python3 run_all.py --casos pruebas/casos_propios/variante2/ pruebas/casos_propios/variante3/ \\
        --salida pruebas/resultados_propios/variantes/ --sin-mediciones
"""

import json
import random
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "src"))

from aceleracion.lectura_variante2 import leer_instancia_variante2      # noqa: E402
from aceleracion.variante2 import resolver_variante2                    # noqa: E402
from cadena_paralela import lectura as lectura_v3                       # noqa: E402
from cadena_paralela.contraejemplo import buscar                        # noqa: E402
from cadena_paralela.generador_dag import a_flujo, generar_dag          # noqa: E402
from cadena_paralela.resolver import resolver_caso                      # noqa: E402

SEMILLA = 2026
CARPETA_V2 = RAIZ / "pruebas" / "casos_propios" / "variante2"
CARPETA_V3 = RAIZ / "pruebas" / "casos_propios" / "variante3"


def _id(i):
    return "E%02d" % i


def _caso(nombre, descripcion, t, c, d, *, B=None, B_conjunto=None, aristas=None,
          cubre=None, costos=None, parciales=None, r=1):
    """Arma el JSON en el formato de la profesora. `cubre[j]` = categorías (1..r) de la auditoría completa de j."""
    n = len(t)
    cubre = cubre or [[1] for _ in range(n)]
    costos = costos or [1] * n
    parciales = parciales or {}
    parametros = {"numero_etapas": n, "numero_categorias_riesgo": r}
    if B is not None:
        parametros["presupuesto_aceleracion_B"] = B
    if B_conjunto is not None:
        parametros["presupuesto_conjunto_aceleracion_y_auditoria"] = B_conjunto
    etapas = []
    for j in range(n):
        riesgos = ["R%02d" % k for k in cubre[j]]
        variaciones = []
        if j + 1 in parciales:
            sub, costo = parciales[j + 1]
            variaciones.append({"id": "parcial", "costo": costo, "riesgos_cubiertos": ["R%02d" % k for k in sub]})
        variaciones.append({"id": "completa", "costo": costos[j], "riesgos_cubiertos": riesgos})
        etapas.append({"id": _id(j + 1), "duracion_normal": t[j], "costo_aceleracion": c[j],
                       "reduccion_tiempo_si_acelera": d[j], "riesgos_cubiertos_auditoria_completa": riesgos,
                       "variaciones_auditoria": variaciones})
    if aristas is None:
        aristas = [(i, i + 1) for i in range(1, n)]
    return nombre, {
        "caso": nombre, "descripcion": descripcion, "parametros": parametros,
        "flujo": a_flujo(aristas),
        "categorias_riesgo": [{"id": "R%02d" % k, "categoria": "riesgo %d" % k, "importancia": 1}
                              for k in range(1, r + 1)],
        "etapas": etapas,
    }


# ------------------------------------------------------------------ Variante 2

def casos_v2():
    rng = random.Random(SEMILLA)
    casos = []
    t, c, d = [10, 12, 8, 15, 9], [4, 6, 3, 7, 5], [3, 5, 2, 6, 4]
    cubre = [[1, 2], [2, 3], [3, 4], [1, 4], [2, 4]]
    casos.append(_caso("01_a_estrella_mayor_que_B",
                       "La auditoría más barata (a* = 11) cuesta más que el presupuesto conjunto B = 10: no hay solución y se avisa.",
                       t, c, d, B_conjunto=10, cubre=cubre, costos=[6, 5, 7, 6, 8], r=4))
    casos.append(_caso("02_a_estrella_igual_a_B",
                       "a* = B: la auditoría óptima gasta todo y no queda nada para acelerar (ahorro 0).",
                       t, c, d, B_conjunto=11, cubre=cubre, costos=[6, 5, 7, 6, 8], r=4))
    casos.append(_caso("03_auditoria_minima",
                       "E01 cubre todo y cuesta 1: a* = 1 y la Variante 2 da lo mismo que la Parte 1 con B = B conjunto − 1 = 12 "
                       "(el caso de costo 0 no se puede escribir en este formato, la lectura exige a_j > 0; se prueba en tests/test_variante2.py).",
                       t, c, d, B=12, B_conjunto=13, cubre=[[1, 2, 3, 4], [2, 3], [3, 4], [1, 4], [2, 4]],
                       costos=[1, 5, 7, 6, 8], r=4))
    casos.append(_caso("04_voraz_no_cabe",
                       "El voraz ponderado toma E02 (1,5 por categoría), luego E03 y E04: cuesta 9 > B = 8, mientras que a* = 8 "
                       "(solo E01) cabe justo. El exacto tiene solución y la pérdida con el voraz no se puede medir.",
                       [6, 6, 6, 6], [0, 2, 2, 2], [3, 3, 3, 3], B_conjunto=8,
                       cubre=[[1, 2, 3, 4], [1, 2], [3], [4]], costos=[8, 3, 3, 3], r=4))
    casos.append(_caso("05_con_parciales",
                       "Con parciales: la parcial de E01 abarata la auditoría; se miden las dos versiones (solo completas y con parciales).",
                       [20, 18, 16, 14, 12, 10], [5, 4, 6, 3, 2, 4], [6, 5, 7, 4, 3, 5], B_conjunto=30,
                       cubre=[[1, 2, 3, 4], [2, 5], [3, 6], [4, 5, 6], [1], [6]], costos=[9, 5, 5, 7, 2, 2], r=6,
                       parciales={1: ([1, 4], 4), 4: ([5], 2)}))
    n, r = 12, 8
    t = [rng.randint(5, 25) for _ in range(n)]
    c = [rng.randint(1, 10) for _ in range(n)]
    d = [rng.randint(1, ti) for ti in t]
    cubre = [sorted(rng.sample(range(1, r + 1), rng.randint(1, 4))) for _ in range(n)]
    for k in range(1, r + 1):                       # factible: cada categoría la cubre alguien
        if not any(k in s for s in cubre):
            cubre[rng.randrange(n)].append(k)
    cubre = [sorted(s) for s in cubre]
    costos = [len(s) * rng.randint(2, 4) for s in cubre]
    parciales = {j + 1: (s[: len(s) // 2], max(1, costos[j] // 2)) for j, s in enumerate(cubre) if len(s) >= 2}
    casos.append(_caso("06_aleatorio_n12",
                       "Aleatorio con semilla 2026: 12 etapas, 8 categorías y parciales en las interacciones que cubren 2 o más.",
                       t, c, d, B_conjunto=60, cubre=cubre, costos=costos, r=r, parciales=parciales))
    return casos


# ------------------------------------------------------------------ Variante 3

def casos_v3():
    casos = []
    ramas = buscar("ramas")
    casos.append(_caso("01_contraejemplo_ramas",
                       "Contraejemplo hallado por cadena_paralela/contraejemplo.py (clase «ramas», semilla 2026): dos ramas en "
                       "paralelo; la heurística gasta en una rama sin bajar la duración y no llega al óptimo.",
                       ramas.t, ramas.c, ramas.d, B=ramas.B, aristas=ramas.aristas))
    cual = buscar("cualquiera")
    casos.append(_caso("02_contraejemplo_minimo",
                       "Contraejemplo más simple hallado (clase «cualquiera»): la mejor razón d/c no es la mejor elección.",
                       cual.t, cual.c, cual.d, B=cual.B, aristas=cual.aristas))
    casos.append(_caso("03_cadena_igual_parte1",
                       "El flujo es una cadena: la Variante 3 (exacto) debe dar lo mismo que la DP de la Parte 1.",
                       [10, 12, 8, 15, 9, 11], [4, 6, 3, 7, 5, 2], [3, 5, 2, 6, 4, 1], B=12))
    casos.append(_caso("04_todo_en_paralelo",
                       "Sin aristas: todas las etapas en paralelo; la duración es la de la etapa más larga y solo conviene acelerar esa.",
                       [10, 30, 20, 25], [3, 4, 2, 5], [5, 10, 8, 9], B=6, aristas=[]))
    casos.append(_caso("05_b_cero",
                       "Presupuesto B = 0 en un DAG con ramas: no se acelera nada y la duración es la ruta más larga.",
                       [5, 7, 3, 6, 4], [2, 2, 2, 2, 2], [1, 2, 1, 2, 1], B=0, aristas=[(1, 2), (1, 3), (2, 4), (3, 4), (4, 5)]))
    for nombre, n, densidad, semilla in (("06_dag_n12_densidad_0_3", 12, 0.3, SEMILLA),
                                         ("07_dag_n16_densidad_0_2", 16, 0.2, SEMILLA + 1)):
        aristas = generar_dag(n, densidad, semilla)
        rng = random.Random(semilla)
        t = [rng.randint(3, 20) for _ in range(n)]
        c = [rng.randint(1, 9) for _ in range(n)]
        d = [rng.randint(0, ti) for ti in t]
        casos.append(_caso(nombre, "DAG aleatorio de generador_dag.generar_dag(n = %d, densidad = %s, semilla = %d), "
                                   "presupuesto de la mitad del costo total." % (n, str(densidad).replace(".", ","), semilla),
                           t, c, d, B=sum(c) // 2, aristas=aristas))
    casos.append(_caso("08_con_ciclo",
                       "A propósito MAL FORMADO: el flujo tiene un ciclo E02 -> E03 -> E04 -> E02. La lectura debe avisarlo "
                       "(la evidencia de la Variante 3 dice ERROR y nombra el ciclo).",
                       [4, 5, 6, 7], [1, 1, 1, 1], [1, 1, 1, 1], B=2, aristas=[(1, 2), (2, 3), (3, 4), (4, 2)]))
    return casos


# ------------------------------------------------------------------ escritura

def _escribir(carpeta, casos):
    carpeta.mkdir(parents=True, exist_ok=True)
    for viejo in carpeta.glob("*.json"):
        viejo.unlink()
    for nombre, datos in casos:
        (carpeta / (nombre + ".json")).write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _resultado_v2(ruta):
    inst = leer_instancia_variante2(ruta)
    partes = []
    versiones = [inst.opciones_auditoria.solo_completas()]
    if inst.opciones_auditoria.hay_parcial:
        versiones.append(inst.opciones_auditoria)
    for op in versiones:
        rv = resolver_variante2(inst.instancia_p1, op, inst.B_conjunto)
        if not rv.hay_solucion:
            partes.append("%s: no hay solución (%s)" % (op.version, rv.motivo_sin_solucion))
        else:
            perdida = "el voraz no cabe" if rv.perdida_real is None else "pérdida con voraz %d" % rv.perdida_real
            partes.append("%s: a* = %g, ahorro %d, duración %d → %d, %s"
                          % (op.version, rv.a_estrella, rv.ahorro_exacto, rv.duracion_original, rv.duracion_final, perdida))
    return "; ".join(partes)


def _resultado_v3(ruta):
    try:
        inst = lectura_v3.leer_instancia(ruta)
    except ValueError as e:
        return "ERROR de lectura (esperado): %s" % str(e).split(": ", 1)[-1]
    res = resolver_caso(inst)
    e, h = res.exacto, res.heuristica
    return ("duración %d → exacto %d, heurística %d (brecha %d)"
            % (res.duracion_original, e.duracion, h.duracion, h.duracion - e.duracion))


def _readme(carpeta, titulo, intro, casos, resultado):
    L = ["# %s" % titulo, "", intro, "",
         "Se generan con semilla fija (no editar a mano):", "", "```",
         "python3 pruebas/casos_propios/generar_casos_v2_v3.py", "```", "",
         "| Caso | n | Qué prueba | Resultado con el código del proyecto |", "| --- | ---: | --- | --- |"]
    for nombre, datos in casos:
        L.append("| `%s.json` | %d | %s | %s |" % (nombre, datos["parametros"]["numero_etapas"], datos["descripcion"],
                                                  resultado(carpeta / (nombre + ".json"))))
    (carpeta / "README.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    v2, v3 = casos_v2(), casos_v3()
    _escribir(CARPETA_V2, v2)
    _escribir(CARPETA_V3, v3)
    _readme(CARPETA_V2, "Casos propios de la Variante 2 (presupuesto conjunto)",
            "Casos de prueba propios, **no** de la profesora. Mismo formato JSON que el caso de la profesora; "
            "el presupuesto es `parametros.presupuesto_conjunto_aceleracion_y_auditoria`. Cada caso dice en `descripcion` qué prueba.",
            v2, _resultado_v2)
    _readme(CARPETA_V3, "Casos propios de la Variante 3 (etapas en paralelo, DAG)",
            "Casos de prueba propios, **no** de la profesora. Mismo formato JSON; el DAG va en `flujo` "
            "(lista de aristas `{\"origen\": \"E01\", \"destino\": \"E02\"}`). La auditoría de estos archivos es mínima "
            "(una categoría) y no es lo que se prueba.", v3, _resultado_v3)
    print("Listo: %d casos en %s y %d en %s" % (len(v2), CARPETA_V2, len(v3), CARPETA_V3))


if __name__ == "__main__":
    main()
