"""Mediciones para las gráficas de la Variante 1 (auditoría ponderada por costo).  [Integrante 3]

Genera, con semilla fija y la mediana de 7 corridas (módulo `registro_mediciones`):

1. Tiempo del voraz ponderado contra el trabajo teórico. Con un costo por interacción
   («solo completas») el trabajo es n·r·min(n, r); con las parciales cada variación es una
   opción más y el trabajo es q·r·min(q, r), con q = número de opciones (completas + parciales).
   Dos familias: aleatoria (n = r, densidad 0,05) y de peor caso (r = 2n − 1; el voraz da
   min(n, r) = n pasos, como en la Parte 2).
                                                         => resultados/mediciones/variante1_tiempo.json
2. Razón costo del voraz / costo mínimo real contra H(d), en las tres familias de densidad de
   la Parte 2 (rala, media, densa), con n entre 3 y 12, r entre 3 y 14 y costos entre 1 y 20.
   El mínimo real sale de `optimo_de_referencia` (fuerza bruta con hasta 12 opciones; si hay
   más, subconjuntos de categorías, r ≤ 16). El costo del voraz es el que se paga después de
   `depurar` (no se paga dos veces la misma interacción), igual que en las evidencias; también
   se guarda el costo sin depurar, que es el que acota el teorema: costo ≤ H(d)·óptimo
   (Chvátal, 1979).                                     => resultados/mediciones/variante1_razon.json

Las parciales se generan así (mismo patrón que el caso de la profesora): cada interacción con
|S_j| ≥ 2 y a_j ≥ 2 tiene, con probabilidad 0,6, una variación parcial que cubre la mitad de sus
categorías (al azar) y cuesta entre el 40 % y el 80 % de la completa (al menos 1 y menos que a_j).

No cambia ningún algoritmo: usa `voraz_ponderado`, `optimo_de_referencia`, `cota_aproximacion`
y `depurar` tal como están. Las gráficas las dibuja el visor (página /graficas) a partir de los JSON.

Uso (desde la raíz del proyecto):
    python3 src/auditoria/experimento_graficas_variante1.py [--instancias N] [--semilla S] [--rapido]
"""

import argparse
import math
import random
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

SRC = Path(__file__).resolve().parents[1]
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from auditoria.auditoria import cota_aproximacion                                            # noqa: E402
from auditoria.enfoques.comparacion.experimento import FAMILIAS, instancia_aleatoria        # noqa: E402
from auditoria.lectura_ponderada import TIPO_COMPLETA, TIPO_PARCIAL, OpcionesAuditoria      # noqa: E402
from auditoria.opciones import depurar                                                       # noqa: E402
from auditoria.ponderada import voraz_ponderado                                              # noqa: E402
from auditoria.resolver import Instancia                                                     # noqa: E402
from auditoria.verificacion_exacta import optimo_de_referencia                               # noqa: E402
from registro_mediciones import (CARPETA, REPETICIONES, SEMILLA, guardar, guardar_experimento,   # noqa: E402
                                 medir, punto)

TAMANOS_TIEMPO = (20, 40, 80, 160, 240, 320)
DENSIDAD_TIEMPO = 0.05                      # la misma familia aleatoria del tiempo de la Parte 2
N_RANGO = (3, 12)
R_RANGO = (3, 14)
COSTO_RANGO = (1, 20)
PROB_PARCIAL = 0.6
INSTANCIAS = 1000                           # por familia, como experimento_ponderada.py

RAPIDO_TAMANOS = (10, 20, 30, 40, 50)
RAPIDO_INSTANCIAS = 20
RAPIDO_REPETICIONES = 3

COMPLETAS, PARCIALES = "solo completas", "con parciales"


# ------------------------------------------------------------------ instancias

def opciones_de(r: int, S: Sequence[Set[int]], a: Sequence[int],
                parciales: Sequence[Tuple[int, Set[int], int]] = ()) -> OpcionesAuditoria:
    """Opciones en el mismo orden que la lectura de la profesora: completas 1..n y parciales n+1, n+2, ...

    `parciales` = [(interacción j (1..n), categorías, costo)].
    """
    n = len(S)
    conjuntos = [set(s) for s in S] + [set(p[1]) for p in parciales]
    costos = list(a) + [p[2] for p in parciales]
    interaccion = list(range(1, n + 1)) + [p[0] for p in parciales]
    tipo = [TIPO_COMPLETA] * n + [TIPO_PARCIAL] * len(parciales)
    original = Instancia("sintetica", r, [set(s) for s in S])
    version = PARCIALES if parciales else COMPLETAS
    return OpcionesAuditoria(Instancia("sintetica", r, conjuntos), costos, interaccion, tipo, n, original,
                             version, len(parciales))


def generar_parciales(rng: random.Random, S: Sequence[Set[int]], a: Sequence[int]) -> List[Tuple[int, Set[int], int]]:
    """Una variación parcial (mitad de las categorías, 40–80 % del costo) para algunas interacciones."""
    parciales = []
    for j, (s, aj) in enumerate(zip(S, a), start=1):
        if len(s) < 2 or aj < 2 or rng.random() >= PROB_PARCIAL:
            continue
        sub = set(rng.sample(sorted(s), len(s) // 2))
        costo = min(aj - 1, max(1, round(aj * rng.uniform(0.4, 0.8))))
        parciales.append((j, sub, costo))
    return parciales


def instancia_tiempo(rng: random.Random, n: int) -> Tuple[int, List[Set[int]], List[int], List[Tuple[int, Set[int], int]]]:
    """Familia aleatoria del tiempo: n = r, densidad 0,05, costos 1–20 y sus parciales."""
    r, S = instancia_aleatoria(rng, n, n, DENSIDAD_TIEMPO)
    a = [rng.randint(*COSTO_RANGO) for _ in range(n)]
    return r, S, a, generar_parciales(rng, S, a)


def instancia_peor(n: int) -> Tuple[int, List[Set[int]], List[int], List[Tuple[int, Set[int], int]]]:
    """Peor caso: r = 2n − 1; cada S_j tiene las n − 1 categorías comunes y una propia (como en la Parte 2).

    Con costos iguales (a_j = 2) el voraz toma una completa y después una opción por paso: n pasos.
    La parcial de j cubre solo su categoría propia y cuesta 1, así que también se dan n pasos.
    """
    r = 2 * n - 1
    comunes = set(range(1, n))
    S = [comunes | {n + j} for j in range(n)]
    a = [2] * n
    parciales = [(j + 1, {n + j}, 1) for j in range(n)]
    return r, S, a, parciales


# ------------------------------------------------------------------ tiempo

def _punto_tiempo(familia: str, version: str, r: int, op: OpcionesAuditoria, n: int, repeticiones: int) -> Dict:
    S, a = op.instancia.S, op.costos
    q = len(S)
    pasos = len(voraz_ponderado(r, S, a)[2])
    tiempo = medir(lambda: voraz_ponderado(r, S, a), repeticiones)
    trabajo = q * r * min(q, r)
    return punto(n, tiempo, trabajo, familia=familia, version=version, n=n, r=r, q=q, pasos=pasos, trabajo=trabajo)


def medir_tiempos(semilla: int, tamanos: Sequence[int], repeticiones: int) -> List[Dict]:
    """Tiempo del voraz ponderado (mediana) en las dos familias, solo completas y con parciales."""
    rng = random.Random(semilla)
    puntos: List[Dict] = []
    for n in tamanos:
        r, S, a, parciales = instancia_tiempo(rng, n)
        puntos.append(_punto_tiempo("aleatoria", COMPLETAS, r, opciones_de(r, S, a), n, repeticiones))
        puntos.append(_punto_tiempo("aleatoria", PARCIALES, r, opciones_de(r, S, a, parciales), n, repeticiones))
        r, S, a, parciales = instancia_peor(n)
        for version, op in ((COMPLETAS, opciones_de(r, S, a)), (PARCIALES, opciones_de(r, S, a, parciales))):
            p = _punto_tiempo("peor", version, r, op, n, repeticiones)
            if p["pasos"] != n:
                raise AssertionError("el peor caso (%s) debería dar %d pasos y dio %d" % (version, n, p["pasos"]))
            puntos.append(p)
        print("  tiempo n = %d: listo" % n, file=sys.stderr, flush=True)
    return puntos


# ------------------------------------------------------------------ razón contra H(d)

def _una_version(r: int, op: OpcionesAuditoria) -> Optional[Dict]:
    """Costo del voraz (depurado y sin depurar), óptimo y H(d) de unas opciones; None si no hay óptimo de referencia."""
    S, a = op.instancia.S, op.costos
    J, costo_bruto, _ = voraz_ponderado(r, S, a)
    referencia = optimo_de_referencia(r, S, a)
    if referencia is None:
        return None
    optimo, _, metodo = referencia
    costo = depurar(J, op).costo_real
    d = max(len(s) for s in S)
    return {"q": len(S), "d": d, "H_d": cota_aproximacion(S), "costo": costo, "costo_sin_depurar": costo_bruto,
            "optimo": optimo, "razon": costo / optimo, "razon_sin_depurar": costo_bruto / optimo, "metodo": metodo}


def razones(semilla: int, cantidad: int) -> List[Dict]:
    """`cantidad` instancias por familia (un solo generador para las tres), en las dos versiones."""
    rng = random.Random(semilla)
    filas: List[Dict] = []
    for familia, p in FAMILIAS.items():
        for _ in range(cantidad):
            n, r = rng.randint(*N_RANGO), rng.randint(*R_RANGO)
            rr, S = instancia_aleatoria(rng, n, r, p)
            a = [rng.randint(*COSTO_RANGO) for _ in range(n)]
            parciales = generar_parciales(rng, S, a)
            for version, op in ((COMPLETAS, opciones_de(rr, S, a)), (PARCIALES, opciones_de(rr, S, a, parciales))):
                fila = _una_version(rr, op)
                if fila is not None:
                    filas.append(dict(fila, familia=familia, version=version, n=n, r=rr))
        print("  razón, familia %s: %d instancias" % (familia, cantidad), file=sys.stderr, flush=True)
    return filas


def _resumen(filas: Sequence[Dict]) -> Dict:
    rz = [f["razon"] for f in filas]
    return {"instancias": len(filas), "optimas": sum(abs(x - 1) < 1e-9 for x in rz),
            "razon_media": sum(rz) / len(rz), "razon_maxima": max(rz),
            "razon_maxima_sin_depurar": max(f["razon_sin_depurar"] for f in filas),
            "superan_H_d": sum(f["razon_sin_depurar"] > f["H_d"] + 1e-9 for f in filas),
            "H_d_maxima": max(f["H_d"] for f in filas)}


def resumir(filas: Sequence[Dict]) -> Dict:
    """Resumen por versión y familia, y la razón máxima agrupada por d (para dibujarla contra H(d))."""
    salida: Dict = {"por_version": {}, "por_d": {}}
    for version in (COMPLETAS, PARCIALES):
        de_v = [f for f in filas if f["version"] == version]
        if not de_v:
            continue
        por_familia = {fam: _resumen([f for f in de_v if f["familia"] == fam]) for fam in FAMILIAS
                       if any(f["familia"] == fam for f in de_v)}
        por_familia["total"] = _resumen(de_v)
        salida["por_version"][version] = por_familia
        grupos: Dict[int, List[Dict]] = {}
        for f in de_v:
            grupos.setdefault(f["d"], []).append(f)
        salida["por_d"][version] = [dict(_resumen(grupos[d]), d=d, H_d=grupos[d][0]["H_d"]) for d in sorted(grupos)]
    metodos: Dict[str, int] = {}
    for f in filas:
        metodos[f["metodo"]] = metodos.get(f["metodo"], 0) + 1
    salida["metodo_optimo"] = metodos
    return salida


# ------------------------------------------------------------------ principal

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Mediciones de la Variante 1 (tiempo y razón contra H(d)).")
    ap.add_argument("--semilla", type=int, default=SEMILLA)
    ap.add_argument("--instancias", type=int, default=INSTANCIAS, help="instancias por familia para la razón")
    ap.add_argument("--mediciones", type=Path, default=CARPETA, help="carpeta de los JSON (resultados/mediciones/)")
    ap.add_argument("--rapido", action="store_true", help="pocos tamaños, instancias y repeticiones (para pruebas)")
    args = ap.parse_args(argv)
    if args.instancias < 1:
        print("error: hace falta al menos una instancia por familia", file=sys.stderr)
        return 2
    tamanos, repeticiones, cantidad = TAMANOS_TIEMPO, REPETICIONES, args.instancias
    if args.rapido:
        tamanos, repeticiones, cantidad = RAPIDO_TAMANOS, RAPIDO_REPETICIONES, min(cantidad, RAPIDO_INSTANCIAS)

    print("== Variante 1: tiempos ==", file=sys.stderr)
    puntos = medir_tiempos(args.semilla, tamanos, repeticiones)
    guardar_experimento(
        args.mediciones, "variante1_tiempo.json", algoritmo="voraz ponderado (Variante 1)",
        formula_teorica="q·r·min(q, r) (q = n con solo completas)", semilla=args.semilla,
        repeticiones=repeticiones, eje_x="trabajo",
        descripcion=("Aleatoria: n = r, densidad %s, costos %d–%d. Peor caso: r = 2n − 1 y n pasos."
                     % (str(DENSIDAD_TIEMPO).replace(".", ","), COSTO_RANGO[0], COSTO_RANGO[1])),
        puntos=puntos)

    print("== Variante 1: razón contra H(d) ==", file=sys.stderr)
    filas = razones(args.semilla, cantidad)
    resumen = resumir(filas)
    guardar(args.mediciones, "variante1_razon.json", {
        "algoritmo": "voraz ponderado (Variante 1)", "semilla": args.semilla, "instancias_por_familia": cantidad,
        "rangos": {"n": N_RANGO, "r": R_RANGO, "costo": COSTO_RANGO, "prob_parcial": PROB_PARCIAL},
        "cota": "costo(voraz) ≤ H(d)·costo(óptimo) (Chvátal, 1979)", **resumen})

    for version, por_familia in resumen["por_version"].items():
        t = por_familia["total"]
        print("  %s: %d instancias, óptimo en %d (%.1f %%), razón máxima %.3f, superan H(d): %d"
              % (version, t["instancias"], t["optimas"], 100.0 * t["optimas"] / t["instancias"],
                 t["razon_maxima"], t["superan_H_d"]), file=sys.stderr)
    print("Listo: %s" % args.mediciones, file=sys.stderr)
    return 1 if any(pf["total"]["superan_H_d"] for pf in resumen["por_version"].values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
