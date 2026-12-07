#!/usr/bin/env python3
"""Verificación experimental de la variante 1 (voraz ponderado): cota H(d) y tiempos.

Uso (desde la raíz del proyecto):

    python3 src/auditoria/variante1_ponderada/experimento_ponderada.py [--instancias N] [--semilla S] [--sin-tiempos]
        [--mediciones CARPETA] [--salida CARPETA] [--solo-imprimir]

Además guarda las mediciones para el visor (`variante1_tiempo.json` y `variante1_razon.json`) y las figuras SVG, en
las dos versiones: «solo completas» y «con parciales». En los tiempos de las mediciones se usan 7 corridas y, junto a
las instancias aleatorias, el peor caso (n pasos del voraz).

Con las mismas tres familias de densidad que el experimento de la Parte 2 (rala p = 0,10; media p = 0,25; densa p = 0,45)
genera N instancias por familia (por defecto 1000) con n entre 3 y 12, r entre 3 y 14 y costos enteros entre 1 y 20. En cada
una compara el costo del voraz ponderado con el costo mínimo real por fuerza bruta y con la cota H(d): debe cumplirse
costo(voraz) <= H(d) · costo(óptimo) siempre (Chvátal, 1979). Después mide el tiempo del voraz con n = r (mediana de 5
corridas) y lo divide entre n·r·min(n, r), que es lo que se deduce en la complejidad.

Semilla fija: mismo código y misma semilla dan los mismos resultados (los tiempos dependen de la máquina). Las tres
familias comparten UN solo generador aleatorio (se siembra una vez y se recorren rala, media y densa en ese orden): con la
semilla 2026 y 1000 instancias por familia da 735, 645 y 650 óptimos (2030 de 3000, 67,7 %), peor razón 1,909 y ninguna
instancia por encima de H(d), que son las cifras del documento de la variante 1.
"""

import argparse
import random
import statistics
import sys
import time
from pathlib import Path
from typing import Dict, List, Sequence

SRC = Path(__file__).resolve().parents[2]
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import registro_mediciones                                                                       # noqa: E402
from auditoria.base.auditoria import cota_aproximacion                                          # noqa: E402
from auditoria.base.experimento_graficas import figura_razon, figura_tiempo, peor_caso_tiempos   # noqa: E402
from auditoria.base.verificacion_exacta import optimo_de_referencia                             # noqa: E402
from auditoria.variante1_ponderada.lectura_ponderada import (OpcionesAuditoria, TIPO_COMPLETA,   # noqa: E402
                                                             TIPO_PARCIAL)
from auditoria.variante1_ponderada.opciones import depurar                                      # noqa: E402
from auditoria.base.enfoques.comparacion.experimento import FAMILIAS, instancia_aleatoria      # noqa: E402
from auditoria.variante1_ponderada.ponderada import fuerza_bruta_ponderada, voraz_ponderado                   # noqa: E402

N_RANGO = (3, 12)
R_RANGO = (3, 14)
COSTO_RANGO = (1, 20)
TAMANOS_TIEMPO = (20, 40, 80, 160, 320)
REPETICIONES = 5
REPETICIONES_MEDICIONES = 7
PROBABILIDAD_PARCIAL = 0.75
SALIDA = Path("pruebas/resultados_propios/variante1_graficas")
MEDICIONES = Path("resultados/mediciones")


def experimento(familia: str, cantidad: int, rng: random.Random) -> Dict:
    """Corre `cantidad` instancias de una familia con el generador `rng` (que se comparte entre familias).

    Devuelve cuántas veces el voraz fue óptimo, la razón media y máxima y cuántas veces superó H(d).
    """
    p = FAMILIAS[familia]
    razones: List[float] = []
    violan = 0
    for _ in range(cantidad):
        n, r = rng.randint(*N_RANGO), rng.randint(*R_RANGO)
        rr, S = instancia_aleatoria(rng, n, r, p)
        a = [rng.randint(*COSTO_RANGO) for _ in range(n)]
        _, costo, _ = voraz_ponderado(rr, S, a)
        optimo, _ = fuerza_bruta_ponderada(rr, S, a)
        razon = costo / optimo
        razones.append(razon)
        violan += razon > cota_aproximacion(S) + 1e-9
    return {"familia": familia, "p": p, "instancias": cantidad, "optimas": sum(abs(x - 1) < 1e-9 for x in razones),
            "razon_media": sum(razones) / cantidad, "razon_max": max(razones), "superan_cota": violan}


def correr(cantidad: int = 1000, semilla: int = 2026) -> List[Dict]:
    """Las tres familias con un único generador sembrado una vez."""
    rng = random.Random(semilla)
    return [experimento(f, cantidad, rng) for f in FAMILIAS]


def medir_tiempos(tamanos: Sequence[int] = TAMANOS_TIEMPO, semilla: int = 2026, repeticiones: int = REPETICIONES) -> List[Dict]:
    """Tiempo del voraz ponderado con n = r (familia rala), mediana de varias corridas, y su cociente con n·r·min(n, r)."""
    filas = []
    for n in tamanos:
        rng = random.Random(semilla)
        rr, S = instancia_aleatoria(rng, n, n, FAMILIAS["ralo"])
        a = [rng.randint(*COSTO_RANGO) for _ in range(n)]
        tiempos = []
        for _ in range(repeticiones):
            t0 = time.perf_counter()
            J, _, pasos = voraz_ponderado(rr, S, a)
            tiempos.append(time.perf_counter() - t0)
        t = statistics.median(tiempos)
        filas.append({"n": n, "pasos": len(pasos), "tiempo_ms": t * 1000, "cociente": t / (n * n * min(n, n))})
    return filas


# ---------------------------------------------------------------- mediciones

def con_parciales(S: Sequence[set], a: Sequence[int], rng: random.Random):
    """Agrega parciales: a 3 de cada 4 interacciones con dos o más categorías, un subconjunto más barato."""
    opciones, costos = list(S), list(a)
    interaccion, tipo = list(range(1, len(S) + 1)), [TIPO_COMPLETA] * len(S)
    for j, s in enumerate(S, start=1):
        if len(s) >= 2 and rng.random() < PROBABILIDAD_PARCIAL:
            parte = set(rng.sample(sorted(s), rng.randint(1, len(s) - 1)))
            opciones.append(parte)
            costos.append(max(1, round(a[j - 1] * len(parte) / len(s))))
            interaccion.append(j)
            tipo.append(TIPO_PARCIAL)
    return opciones, OpcionesAuditoria(None, costos, interaccion, tipo, len(S))


def _resumir(filas: Sequence[Dict]) -> Dict:
    return {"instancias": len(filas),
            "optimas": sum(f["razon"] <= 1 + 1e-9 for f in filas),
            "razon_media": sum(f["razon"] for f in filas) / len(filas),
            "razon_maxima": max(f["razon"] for f in filas),
            "superan_H_d": sum(f["razon"] > f["H_d"] + 1e-9 for f in filas),
            "H_d_maxima": max(f["H_d"] for f in filas)}


def datos_razon(cantidad: int = 1000, semilla: int = 2026) -> Dict[str, tuple]:
    """(filas, resumen) de cada versión sobre las MISMAS instancias.

    Las completas salen del mismo generador y en el mismo orden que `correr`, así que sus cifras coinciden.
    Las parciales usan un generador aparte. El mínimo real es el de `optimo_de_referencia`.
    """
    rng, rng_parciales = random.Random(semilla), random.Random(semilla + 1)
    filas = {"completas": [], "parciales": []}
    for familia, p in FAMILIAS.items():
        for _ in range(cantidad):
            n, r = rng.randint(*N_RANGO), rng.randint(*R_RANGO)
            rr, S = instancia_aleatoria(rng, n, r, p)
            a = [rng.randint(*COSTO_RANGO) for _ in range(n)]
            _, costo, _ = voraz_ponderado(rr, S, a)
            optimo = fuerza_bruta_ponderada(rr, S, a)[0]
            filas["completas"].append({"familia": familia, "razon": costo / optimo, "H_d": cota_aproximacion(S)})

            opciones, datos = con_parciales(S, a, rng_parciales)
            J = voraz_ponderado(rr, opciones, datos.costos)[0]
            optimo_p = optimo_de_referencia(rr, opciones, datos.costos)[0]
            filas["parciales"].append({"familia": familia, "razon": depurar(J, datos).costo_real / optimo_p,
                                       "H_d": cota_aproximacion(opciones)})
    salida = {}
    for version, todas in filas.items():
        resumen = {f: _resumir([x for x in todas if x["familia"] == f]) for f in FAMILIAS}
        resumen["total"] = _resumir(todas)
        salida[version] = (todas, resumen)
    return salida


def medir_series(semilla: int = 2026, tamanos: Sequence[int] = TAMANOS_TIEMPO,
                 repeticiones: int = REPETICIONES_MEDICIONES) -> List[Dict]:
    """Tiempo del voraz ponderado contra q·r·min(q, r), con q = opciones (q = n sin parciales).

    «aleatoria»: n = r, familia rala. «peor»: r = 2n − 1 y n pasos del voraz. En las dos versiones.
    """
    filas = []
    for n in tamanos:
        rng = random.Random(semilla)
        rr, S = instancia_aleatoria(rng, n, n, FAMILIAS["ralo"])
        a = [rng.randint(*COSTO_RANGO) for _ in range(n)]
        r_peor, S_peor = peor_caso_tiempos(n)
        mitades = [set(sorted(s)[:len(s) // 2]) for s in S_peor]
        con_p, datos_p = con_parciales(S, a, random.Random(semilla + 1))
        for familia, r, conjuntos, costos in (
                ("aleatoria", rr, S, a),
                ("peor", r_peor, S_peor, [1] * n),
                ("aleatoria_parciales", rr, con_p, datos_p.costos),
                ("peor_parciales", r_peor, S_peor + mitades, [1] * (2 * n))):
            tiempos, pasos = [], 0
            for _ in range(repeticiones):
                t0 = time.perf_counter()
                _, _, traza = voraz_ponderado(r, conjuntos, costos)
                tiempos.append(time.perf_counter() - t0)
                pasos = len(traza)
            q = len(conjuntos)
            trabajo = q * r * min(q, r)
            t = statistics.median(tiempos)
            filas.append({"familia": familia, "n": n, "r": r, "q": q, "pasos": pasos, "trabajo": trabajo,
                          "tiempo_s": t, "tiempo_por_trabajo": t / trabajo})
    return filas


def guardar_mediciones(mediciones: Path, salida: Path, cantidad: int, semilla: int) -> None:
    """Escribe los JSON para el visor y las figuras SVG."""
    salida.mkdir(parents=True, exist_ok=True)
    tiempos = medir_series(semilla)
    razones = datos_razon(cantidad, semilla)
    registro_mediciones.guardar(mediciones, "variante1_tiempo.json", {
        "algoritmo": "voraz_ponderado", "semilla": semilla, "puntos": tiempos})
    registro_mediciones.guardar(mediciones, "variante1_razon.json", {
        "algoritmo": "voraz_ponderado_vs_optimo", "semilla": semilla, "instancias_por_familia": cantidad,
        "resumen": razones["completas"][1], "resumen_parciales": razones["parciales"][1]})
    figura_tiempo([f for f in tiempos if f["familia"] in ("aleatoria", "peor")], salida / "figura_v1_tiempo.svg",
                  titulo="Variante 1: tiempo del voraz ponderado frente a n · r · min(n, r)")
    for version, (filas, resumen) in razones.items():
        figura_razon(filas, resumen, salida / ("figura_v1_razon_%s.svg" % version),
                     titulo="Variante 1 (%s): razón voraz/óptimo frente a H(d)"
                            % ("solo completas" if version == "completas" else "con parciales"),
                     subtitulo="%d instancias (n ≤ 12, r ≤ 14, semilla %d); la línea roja es la cota H(d)"
                               % (resumen["total"]["instancias"], semilla),
                     eje_y="Razón costo voraz / costo óptimo")


def formatear(resultados: Sequence[Dict], tiempos: Sequence[Dict] = ()) -> str:
    total = sum(r["instancias"] for r in resultados)
    optimas = sum(r["optimas"] for r in resultados)
    L = ["Voraz ponderado contra el óptimo por fuerza bruta (%d instancias; n %d–%d, r %d–%d, costos %d–%d)." % (
        total, N_RANGO[0], N_RANGO[1], R_RANGO[0], R_RANGO[1], COSTO_RANGO[0], COSTO_RANGO[1]), "",
        "%-8s %-5s %10s %14s %12s %13s %13s" % ("Familia", "p", "Instancias", "Voraz óptimo", "Razón media", "Razón máxima", "Superan H(d)")]
    for r in resultados:
        L.append("%-8s %-5.2f %10d %8d (%4.1f%%) %12.3f %13.3f %13d" % (
            r["familia"], r["p"], r["instancias"], r["optimas"], 100.0 * r["optimas"] / r["instancias"],
            r["razon_media"], r["razon_max"], r["superan_cota"]))
    L += ["", "Total: óptimo en %d de %d (%.1f %%); peor razón %.3f; instancias que superan H(d): %d." % (
        optimas, total, 100.0 * optimas / total, max(r["razon_max"] for r in resultados), sum(r["superan_cota"] for r in resultados))]
    if tiempos:
        L += ["", "Tiempo del voraz con n = r (familia rala, mediana de %d corridas):" % REPETICIONES, "",
              "%6s %7s %13s %26s" % ("n = r", "Pasos", "Tiempo (ms)", "Tiempo / (n·r·min(n, r)) s")]
        for f in tiempos:
            L.append("%6d %7d %13.4f %26.2e" % (f["n"], f["pasos"], f["tiempo_ms"], f["cociente"]))
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Verificación experimental de la variante 1 (voraz ponderado).")
    ap.add_argument("--instancias", type=int, default=1000, help="instancias por familia (por defecto 1000)")
    ap.add_argument("--semilla", type=int, default=2026)
    ap.add_argument("--sin-tiempos", action="store_true", help="no medir los tiempos")
    ap.add_argument("--mediciones", type=Path, default=MEDICIONES, help="carpeta de los JSON de mediciones")
    ap.add_argument("--salida", type=Path, default=SALIDA, help="carpeta de las figuras SVG")
    ap.add_argument("--solo-imprimir", action="store_true", help="no escribir mediciones ni figuras")
    a = ap.parse_args(argv)
    if a.instancias < 1:
        print("error: hace falta al menos una instancia por familia", file=sys.stderr)
        return 2
    resultados = correr(a.instancias, a.semilla)
    print(formatear(resultados, [] if a.sin_tiempos else medir_tiempos(semilla=a.semilla)))
    if not a.solo_imprimir:
        guardar_mediciones(a.mediciones, a.salida, a.instancias, a.semilla)
    return 1 if any(r["superan_cota"] for r in resultados) else 0


if __name__ == "__main__":
    raise SystemExit(main())
