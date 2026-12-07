#!/usr/bin/env python3
"""Datos y figuras de la Parte 1 y Variante 2 (Integrante 1).

Genera, con semilla fija y sin dependencias externas (cero matplotlib):
1. Parte 1 — Barrido en n (con B fijo): tiempo medido (mediana) vs n y T_teorico = n * B.
2. Parte 1 — Barrido en B (con n fijo): tiempo medido (mediana) vs B y T_teorico = n * B.
3. Parte 1 — Cociente T_medido / (n * B) para ambos barridos (verifica comportamiento constante).
4. Variante 2 — Barrido en B conjunto: perdida real de ahorro (por usar voraz en vez de a*)
   contra la cota teorica maxima, en la instancia sintetica de brecha y en el caso de la
   profesora medido con sus dos versiones (solo completas y con parciales).
5. Variante 2 — Tiempo del algoritmo (a* + DP) contra T(n, r, q, B), en tres barridos de cinco
   tamaños, uno por cada término del costo: n · (B - a*) (la DP), 2^q · q · r (a* por fuerza bruta,
   q <= 12) y 2^r · q (a* por subconjuntos de categorias, q > 12).
6. Exporta figuras SVG de alta resolucion, CSV, JSON (y JSON en resultados/mediciones/)
   y una vista_previa.html.

Uso (desde la raiz del proyecto):
    python3 src/aceleracion/base/experimento_graficas.py
"""

import argparse
import csv
import gc
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

SRC = Path(__file__).resolve().parents[2]
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from aceleracion.base.aceleracion import resolver as resolver_dp                     # noqa: E402
from aceleracion.variante2_presupuesto.lectura_variante2 import leer_instancia_variante2              # noqa: E402
from aceleracion.base.resolver import InstanciaAceleracion                           # noqa: E402
from aceleracion.variante2_presupuesto.variante2 import resolver_variante2                            # noqa: E402
from auditoria.variante1_ponderada.lectura_ponderada import OpcionesAuditoria, TIPO_UNICA           # noqa: E402
from auditoria.base.resolver import Instancia as InstanciaAuditoria                  # noqa: E402
from registro_mediciones import guardar                                        # noqa: E402

SALIDA_DEFAULT = Path("pruebas/resultados_propios/parte1_v2_graficas")
MEDICIONES_DEFAULT = Path("resultados/mediciones")

TAMANOS_N = (20, 40, 80, 160, 320, 640)
B_FIJO = 500

TAMANOS_B = (50, 100, 200, 400, 800, 1600)
N_FIJO = 200

REPETICIONES = 7

# Barridos de tiempo de la Variante 2: en cada uno domina un término distinto del costo.
V2_TAMANOS_N = (40, 80, 160, 320, 640)      # DP, con r = 6 y q = 20 fijos
V2_TAMANOS_Q = (4, 6, 8, 10, 12)            # a* por fuerza bruta, con r = 8
V2_TAMANOS_R = (8, 10, 12, 14, 16)          # a* por subconjuntos de categorias, con q = 60
V2_B_DP = 500
V2_N_CHICO = 5                              # etapas cuando se mide a*: la DP casi no pesa
V2_B_CHICO = 50

COLORES = {
    "barrido_n": "#2F6DB2",
    "barrido_b": "#3A7D44",
    "teorico": "#777777",
    "perdida_real": "#2F6DB2",
    "cota_teorica": "#C0392B",
    "prof_completas": "#7D3C98",
    "prof_parciales": "#B7791F",
}


def _mediana(valores: Sequence[float]) -> float:
    return statistics.median(valores) if valores else 0.0


def _esc(texto: str) -> str:
    return texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _instancia_p1_fija(n: int, B: int, semilla: int) -> Tuple[List[int], List[int], List[int], int]:
    """Genera una instancia de Parte 1 reproducible con B explicito."""
    rng = random.Random(semilla)
    t = [rng.randint(5, 30) for _ in range(n)]
    c = [rng.randint(1, 15) for _ in range(n)]
    d = [rng.randint(1, ti) for ti in t]
    return t, c, d, B


# --------------------------------------------------------------- mediciones P1

def medir_parte1_vs_n(semilla: int, repeticiones: int = REPETICIONES) -> List[dict]:
    """Barre n con B fijo = B_FIJO y toma la mediana de tiempo de la DP."""
    filas: List[dict] = []
    for idx, n in enumerate(TAMANOS_N):
        t, c, d, B = _instancia_p1_fija(n, B_FIJO, semilla + idx)
        gc.collect()
        tiempos: List[float] = []
        for _ in range(repeticiones):
            t0 = time.perf_counter()
            resolver_dp(t, c, d, B)
            tiempos.append(time.perf_counter() - t0)
        med = _mediana(tiempos)
        trabajo = n * B
        filas.append({
            "experimento": "parte1_vs_n",
            "n": n,
            "B": B,
            "trabajo": trabajo,
            "tiempo_s": med,
            "cociente": med / trabajo,
        })
    return filas


def medir_parte1_vs_b(semilla: int, repeticiones: int = REPETICIONES) -> List[dict]:
    """Barre B con n fijo = N_FIJO y toma la mediana de tiempo de la DP."""
    filas: List[dict] = []
    t, c, d, _ = _instancia_p1_fija(N_FIJO, 100, semilla + 100)
    for B in TAMANOS_B:
        gc.collect()
        tiempos: List[float] = []
        for _ in range(repeticiones):
            t0 = time.perf_counter()
            resolver_dp(t, c, d, B)
            tiempos.append(time.perf_counter() - t0)
        med = _mediana(tiempos)
        trabajo = N_FIJO * B
        filas.append({
            "experimento": "parte1_vs_B",
            "n": N_FIJO,
            "B": B,
            "trabajo": trabajo,
            "tiempo_s": med,
            "cociente": med / trabajo,
        })
    return filas


# --------------------------------------------------------------- mediciones V2

def _instancia_sintetica_v2_brecha(semilla: int = 2026) -> Tuple[InstanciaAceleracion, OpcionesAuditoria]:
    """Instancia sintetica de Variante 2 donde el voraz ponderado pierde frente a a*.

    Cuatro opciones de auditoria sobre 6 categorias (las interacciones 1..4):
    1. {1,2,3,4,5} con costo 11: mejor ratio inicial (11/5 = 2.20), asi que el voraz
       la elige primero, pero deja la categoria 6 sin cubrir.
    2. {1,2,3} con costo 7 y 3. {4,5,6} con costo 7: juntas cubren {1..6}.
    4. {6} con costo 6: tras la opcion 1 solo aporta la categoria 6 (ratio 6 > 7/3).
    El optimo combina las opciones 2 y 3 (7 + 7 = 14), asi que a* = 14; el voraz
    paga 11 + 6 = 17 > 14. Esa brecha permite observar la perdida real de ahorro
    frente a la cota teorica por H(d).
    """
    rng = random.Random(semilla)
    n = 12
    t = [rng.randint(12, 35) for _ in range(n)]
    c = [rng.randint(3, 12) for _ in range(n)]
    d = [rng.randint(2, ti - 2) for ti in t]
    inst_p1 = InstanciaAceleracion(
        nombre="v2_barrido_sintetico",
        t=t,
        c=c,
        d=d,
        B=50,
        ids_etapa=tuple("E%02d" % i for i in range(1, n + 1)),
    )
    # 6 categorias; las cuatro opciones y sus costos se describen en el docstring.
    r = 6
    S = [
        {1, 2, 3, 4, 5},  # opcion 1, costo 11 (ratio 11/5 = 2.20, la mejor inicial)
        {1, 2, 3},        # opcion 2, costo 7
        {4, 5, 6},        # opcion 3, costo 7
        {6},              # opcion 4, costo 6
    ]
    costos = [11, 7, 7, 6]
    inst_aud = InstanciaAuditoria(
        nombre="v2_barrido_sintetico",
        r=r,
        S=S,
        ids_interaccion=("E01", "E02", "E03", "E04"),
    )
    opciones = OpcionesAuditoria(
        instancia=inst_aud,
        costos=costos,
        interaccion=[1, 2, 3, 4],
        tipo=[TIPO_UNICA] * 4,
        n=4,
        original=inst_aud,
        version="única",
        n_parciales=0,
    )
    return inst_p1, opciones


def medir_variante2_barrido_B(semilla: int = 2026) -> List[dict]:
    """Barre el presupuesto conjunto B y registra perdida real vs cota teorica."""
    # Usamos tanto el caso de la profesora (si existe) como la instancia con brecha voraz/optimo
    ruta_prof = Path("casos/entrada_G3_mochila_20_nodos.json")
    filas: List[dict] = []

    inst_sint, op_sint = _instancia_sintetica_v2_brecha(semilla)
    # a* = 14, costo_voraz = 17, sum(c) ~ 85 -> barremos B de 14 a 95
    presupuestos_sint = list(range(14, 96, 6))
    for B in presupuestos_sint:
        res = resolver_variante2(inst_sint, op_sint, B)
        perdida_r = res.perdida_real if res.perdida_real is not None else res.ahorro_exacto
        filas.append({
            "caso": "sintetico_brecha",
            "B": B,
            "a_estrella": res.a_estrella,
            "costo_voraz": res.costo_voraz_auditoria,
            "hay_solucion_voraz": res.hay_solucion_voraz,
            "ahorro_exacto": res.ahorro_exacto,
            "ahorro_con_voraz": res.ahorro_con_voraz if res.ahorro_con_voraz is not None else 0,
            "perdida_real": perdida_r,
            "cota_teorica": res.perdida_teorica_max,
            "H_d": res.cota_Hd,
            "tiempo_s": res.tiempo_s,
        })

    if ruta_prof.exists():
        inst_prof = leer_instancia_variante2(ruta_prof)
        if inst_prof is not None:
            versiones = (
                ("caso_profesora_completas", inst_prof.opciones_auditoria.solo_completas()),
                ("caso_profesora_parciales", inst_prof.opciones_auditoria),
            )
            for nombre_caso, opciones in versiones:
                for B in range(25, 136, 10):
                    res = resolver_variante2(
                        inst_prof.instancia_p1,
                        opciones,
                        B,
                    )
                    if not res.hay_solucion:
                        continue
                    perdida_r = res.perdida_real if res.perdida_real is not None else res.ahorro_exacto
                    filas.append({
                        "caso": nombre_caso,
                        "B": B,
                        "a_estrella": res.a_estrella,
                        "costo_voraz": res.costo_voraz_auditoria,
                        "hay_solucion_voraz": res.hay_solucion_voraz,
                        "ahorro_exacto": res.ahorro_exacto,
                        "ahorro_con_voraz": res.ahorro_con_voraz if res.ahorro_con_voraz is not None else 0,
                        "perdida_real": perdida_r,
                        "cota_teorica": res.perdida_teorica_max,
                        "H_d": res.cota_Hd,
                        "tiempo_s": res.tiempo_s,
                    })
    return filas


def _instancia_v2_tiempo(n: int, q: int, r: int, semilla: int) -> Tuple[InstanciaAceleracion, OpcionesAuditoria]:
    """Instancia reproducible y factible de la Variante 2, con costos de auditoria positivos.

    Cada opcion cubre cada categoria con probabilidad 0,3; las categorias se reparten primero entre
    las opciones para que ninguna quede sin cubrir ni haya opciones vacias.
    """
    rng = random.Random(semilla)
    t, c, d, _ = _instancia_p1_fija(n, 0, semilla)
    inst_p1 = InstanciaAceleracion(nombre="v2_tiempo", t=t, c=c, d=d, B=0,
                                   ids_etapa=tuple("E%02d" % i for i in range(1, n + 1)))
    S = [{cat for cat in range(1, r + 1) if rng.random() < 0.3} for _ in range(q)]
    for i in range(max(q, r)):
        S[i % q].add(i % r + 1)
    costos = [rng.randint(1, 9) for _ in range(q)]
    inst_aud = InstanciaAuditoria(nombre="v2_tiempo", r=r, S=S,
                                  ids_interaccion=tuple("I%02d" % i for i in range(1, q + 1)))
    opciones = OpcionesAuditoria(instancia=inst_aud, costos=costos, interaccion=list(range(1, q + 1)),
                                 tipo=[TIPO_UNICA] * q, n=q, original=inst_aud, version="única", n_parciales=0)
    return inst_p1, opciones


def _transiciones_subconjuntos(r: int, S: Sequence[set]) -> int:
    """Cuenta las transiciones que realiza `minimo_por_subconjuntos`: desde cada estado alcanzable,
    las opciones que cubren la primera categoría que falta. Solo para medir; no calcula costos.
    """
    mascaras = [sum(1 << (cat - 1) for cat in s) for s in S]
    completo = (1 << r) - 1
    alcanzables, transiciones = {0}, 0
    for estado in range(completo):
        if estado not in alcanzables:
            continue
        falta = ~estado & completo
        bit = falta & -falta
        for m in mascaras:
            if m & bit:
                transiciones += 1
                alcanzables.add(estado | m)
    return transiciones


def medir_variante2_tiempo(semilla: int = 2026, repeticiones: int = REPETICIONES) -> List[dict]:
    """Mediana del tiempo del algoritmo exacto de la Variante 2 (a* + DP) en tres barridos.

    El tiempo es `ResultadoVariante2.tiempo_s`, que no incluye la comparacion con el voraz.
    """
    # (familia, tamaños, (n, q, r, B) según el tamaño, valor teórico del término que domina)
    barridos = (
        ("dp_vs_n", V2_TAMANOS_N, lambda x: (x, 20, 6, V2_B_DP),
         lambda n, q, r, B, a: n * (B - a)),
        ("a_estrella_fuerza_bruta_vs_q", V2_TAMANOS_Q, lambda x: (V2_N_CHICO, x, 8, V2_B_CHICO),
         lambda n, q, r, B, a: 2 ** q * q * r),
        ("a_estrella_subconjuntos_vs_r", V2_TAMANOS_R, lambda x: (V2_N_CHICO, 60, x, V2_B_CHICO),
         lambda n, q, r, B, a: 2 ** r * q),
    )
    filas: List[dict] = []
    for familia, tamanos, parametros, teorico in barridos:
        for tamano in tamanos:
            n, q, r, B = parametros(tamano)
            inst_p1, opciones = _instancia_v2_tiempo(n, q, r, semilla + tamano)
            gc.collect()
            corridas = [resolver_variante2(inst_p1, opciones, B) for _ in range(repeticiones)]
            res = corridas[0]
            if not res.hay_solucion:
                raise ValueError("instancia de medición sin solución: %s = %d" % (familia, tamano))
            med = _mediana([x.tiempo_s for x in corridas])
            valor = teorico(n, q, r, B, int(res.a_estrella))
            transiciones = (_transiciones_subconjuntos(r, opciones.instancia.S)
                            if familia == "a_estrella_subconjuntos_vs_r" else None)
            filas.append({
                "familia": familia, "tamano": tamano, "n": n, "q": q, "r": r, "B": B,
                "a_estrella": res.a_estrella, "metodo_a_estrella": res.metodo_a_estrella,
                "tiempo_s": med, "valor_teorico": valor, "cociente": med / valor,
                "transiciones": transiciones,
                "tiempo_por_transicion": med / transiciones if transiciones else None,
            })
    return filas


# --------------------------------------------------------------------- SVG

def _svg_inicio(titulo: str, subtitulo: str) -> List[str]:
    return [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1120" viewBox="0 0 900 560">',
        '<rect width="900" height="560" fill="#ffffff"/>',
        '<text x="450" y="30" text-anchor="middle" font-family="DejaVu Sans, sans-serif" '
        'font-size="20" font-weight="bold" fill="#1f2937">%s</text>' % _esc(titulo),
        '<text x="450" y="52" text-anchor="middle" font-family="DejaVu Sans, sans-serif" '
        'font-size="13" fill="#555555">%s</text>' % _esc(subtitulo),
    ]


def _linea(x1: float, y1: float, x2: float, y2: float, color: str = "#cccccc",
           ancho: float = 1.0, guion: str = "") -> str:
    d = ' stroke-dasharray="%s"' % guion if guion else ""
    return ('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" '
            'stroke-width="%.2f"%s/>' % (x1, y1, x2, y2, color, ancho, d))


def _texto(x: float, y: float, texto: str, tam: float = 12, ancla: str = "start",
           color: str = "#333333", negrita: bool = False, rotar: bool = False) -> str:
    peso = ' font-weight="bold"' if negrita else ""
    transform = ' transform="rotate(-90 %.2f %.2f)"' % (x, y) if rotar else ""
    return ('<text x="%.2f" y="%.2f" text-anchor="%s" font-family="DejaVu Sans, sans-serif" '
            'font-size="%.1f" fill="%s"%s%s>%s</text>'
            % (x, y, ancla, tam, color, peso, transform, _esc(texto)))


def _escala_lin(v: float, vmin: float, vmax: float, p0: float, p1: float) -> float:
    t = (v - vmin) / (vmax - vmin) if vmax != vmin else 0.5
    return p0 + t * (p1 - p0)


def figura_lineal_con_teorica(
    filas: Sequence[dict],
    clave_x: str,
    titulo: str,
    subtitulo: str,
    etiqueta_x: str,
    color_serie: str,
    nombre_serie: str,
    destino: Path,
) -> None:
    """Dibuja tiempo medido (ms) vs variable (n o B) junto con recta teorica c * n * B."""
    left, right, top, bottom = 95, 35, 82, 82
    p0x, p1x = left, 900 - right
    p0y, p1y = 560 - bottom, top

    xs = [float(f[clave_x]) for f in filas]
    ys = [f["tiempo_s"] * 1000.0 for f in filas]
    # Constante de proporcionalidad c ajustada por minimos cuadrados pasando por el origen
    trabajos = [float(f["trabajo"]) for f in filas]
    c_fit = sum(w * y for w, y in zip(trabajos, ys)) / sum(w * w for w in trabajos)
    ys_teo = [c_fit * w for w in trabajos]

    xmin, xmax = 0.0, max(xs) * 1.08
    ymin, ymax = 0.0, max(max(ys), max(ys_teo)) * 1.15

    partes = _svg_inicio(titulo, subtitulo)
    partes.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#fbfbfb" stroke="#cccccc"/>'
                  % (left, top, p1x - p0x, p0y - top))

    for k in range(6):
        vx = xmin + (xmax - xmin) * k / 5.0
        px = _escala_lin(vx, xmin, xmax, p0x, p1x)
        partes.append(_linea(px, p0y, px, p1y, "#e5e7eb", 1.0))
        partes.append(_texto(px, p0y + 18, "%d" % round(vx), 11, "middle", "#555555"))

        vy = ymin + (ymax - ymin) * k / 5.0
        py = _escala_lin(vy, ymin, ymax, p0y, p1y)
        partes.append(_linea(p0x, py, p1x, py, "#e5e7eb", 1.0))
        partes.append(_texto(p0x - 10, py + 4, "%.2f" % vy, 11, "end", "#555555"))

    partes.append(_linea(p0x, p0y, p1x, p0y, "#888888", 1.2))
    partes.append(_linea(p0x, p0y, p0x, p1y, "#888888", 1.2))
    partes.append(_texto((p0x + p1x) / 2, 548, etiqueta_x, 13, "middle"))
    partes.append(_texto(24, (p0y + p1y) / 2, "Tiempo medido (ms)", 13, "middle", rotar=True))

    # Curva teorica
    coords_teo = [(_escala_lin(x, xmin, xmax, p0x, p1x), _escala_lin(yt, ymin, ymax, p0y, p1y))
                  for x, yt in zip(xs, ys_teo)]
    for (x1, y1), (x2, y2) in zip(coords_teo, coords_teo[1:]):
        partes.append(_linea(x1, y1, x2, y2, COLORES["teorico"], 2.0, "6 4"))

    # Curva medida
    coords = [(_escala_lin(x, xmin, xmax, p0x, p1x), _escala_lin(y, ymin, ymax, p0y, p1y))
              for x, y in zip(xs, ys)]
    for (x1, y1), (x2, y2) in zip(coords, coords[1:]):
        partes.append(_linea(x1, y1, x2, y2, color_serie, 2.4))
    for x, y in coords:
        partes.append('<circle cx="%.2f" cy="%.2f" r="4.5" fill="%s" stroke="#ffffff" stroke-width="1.3"/>'
                      % (x, y, color_serie))

    # Leyenda
    partes.append(_linea(p0x + 16, top + 20, p0x + 44, top + 20, color_serie, 2.4))
    partes.append(_texto(p0x + 52, top + 24, nombre_serie, 12))
    partes.append(_linea(p0x + 16, top + 42, p0x + 44, top + 42, COLORES["teorico"], 2.0, "6 4"))
    partes.append(_texto(p0x + 52, top + 46, "Curva teórica c · n · B (crecimiento lineal)", 12))

    partes.append("</svg>")
    destino.write_text("\n".join(partes) + "\n", encoding="utf-8")


def figura_cociente(filas_n: Sequence[dict], filas_b: Sequence[dict], destino: Path) -> None:
    """Dibuja el cociente T_medido / (n * B) (en nanosegundos por celda) para ambos barridos."""
    left, right, top, bottom = 95, 35, 82, 82
    p0x, p1x = left, 900 - right
    p0y, p1y = 560 - bottom, top

    # Escala normalizada en X: fraccion del trabajo maximo de cada serie (0..1)
    max_wn = max(f["trabajo"] for f in filas_n)
    max_wb = max(f["trabajo"] for f in filas_b)
    coc_n = [f["cociente"] * 1e9 for f in filas_n]  # nanosegundos por celda DP
    coc_b = [f["cociente"] * 1e9 for f in filas_b]

    ymax = max(max(coc_n), max(coc_b)) * 1.35
    ymin = 0.0
    xmin, xmax = 0.0, 1.05

    partes = _svg_inicio(
        "Cociente T_medido / (n · B) en la DP de la Parte 1",
        "Nanosegundos por celda de la tabla DP; Θ(n · B) exige que el cociente se mantenga acotado",
    )
    partes.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#fbfbfb" stroke="#cccccc"/>'
                  % (left, top, p1x - p0x, p0y - top))

    for k in range(6):
        vx = k / 5.0
        px = _escala_lin(vx, xmin, xmax, p0x, p1x)
        partes.append(_linea(px, p0y, px, p1y, "#e5e7eb", 1.0))
        partes.append(_texto(px, p0y + 18, "%d %%" % round(vx * 100), 11, "middle", "#555555"))

        vy = ymax * k / 5.0
        py = _escala_lin(vy, ymin, ymax, p0y, p1y)
        partes.append(_linea(p0x, py, p1x, py, "#e5e7eb", 1.0))
        partes.append(_texto(p0x - 10, py + 4, "%.1f" % vy, 11, "end", "#555555"))

    partes.append(_linea(p0x, p0y, p1x, p0y, "#888888", 1.2))
    partes.append(_linea(p0x, p0y, p0x, p1y, "#888888", 1.2))
    partes.append(_texto((p0x + p1x) / 2, 548, "Fracción del tamaño máximo evaluado (n · B)", 13, "middle"))
    partes.append(_texto(24, (p0y + p1y) / 2, "T_medido / (n · B)  [ns / celda]", 13, "middle", rotar=True))

    # Linea promedio global
    prom = sum(coc_n + coc_b) / len(coc_n + coc_b)
    py_prom = _escala_lin(prom, ymin, ymax, p0y, p1y)
    partes.append(_linea(p0x, py_prom, p1x, py_prom, COLORES["teorico"], 1.8, "6 4"))

    for serie, max_w, color, idx_leg, nombre in (
        (filas_n, max_wn, COLORES["barrido_n"], 0, "Barrido en n (B = %d fijo)" % B_FIJO),
        (filas_b, max_wb, COLORES["barrido_b"], 1, "Barrido en B (n = %d fijo)" % N_FIJO),
    ):
        coords = [
            (_escala_lin(f["trabajo"] / max_w, xmin, xmax, p0x, p1x),
             _escala_lin(f["cociente"] * 1e9, ymin, ymax, p0y, p1y))
            for f in serie
        ]
        for (x1, y1), (x2, y2) in zip(coords, coords[1:]):
            partes.append(_linea(x1, y1, x2, y2, color, 2.2))
        for x, y in coords:
            partes.append('<circle cx="%.2f" cy="%.2f" r="4.3" fill="%s" stroke="#ffffff" stroke-width="1.2"/>'
                          % (x, y, color))
        partes.append(_linea(p0x + 16, top + 20 + 22 * idx_leg, p0x + 44, top + 20 + 22 * idx_leg, color, 2.4))
        partes.append(_texto(p0x + 52, top + 24 + 22 * idx_leg, nombre, 12))

    partes.append(_linea(p0x + 16, top + 64, p0x + 44, top + 64, COLORES["teorico"], 1.8, "6 4"))
    partes.append(_texto(p0x + 52, top + 68, "Constante media: %.1f ns/celda" % prom, 12))
    partes.append("</svg>")
    destino.write_text("\n".join(partes) + "\n", encoding="utf-8")


def figura_variante2_perdida(filas_v2: Sequence[dict], destino: Path) -> None:
    """Dibuja perdida real de ahorro vs cota teorica barriendo B conjunto."""
    serie = [f for f in filas_v2 if f["caso"] == "sintetico_brecha"]
    left, right, top, bottom = 95, 35, 82, 82
    p0x, p1x = left, 900 - right
    p0y, p1y = 560 - bottom, top

    bs = [float(f["B"]) for f in serie]
    reales = [float(f["perdida_real"]) for f in serie]
    cotas = [float(f["cota_teorica"]) for f in serie]

    xmin, xmax = min(bs) * 0.9, max(bs) * 1.05
    ymin, ymax = 0.0, max(max(reales), max(cotas), 1.0) * 1.2

    partes = _svg_inicio(
        "Variante 2: Pérdida real de ahorro vs cota teórica barriendo B",
        "Diferencia de ahorro entre pagar a* = %g (óptimo) y usar el voraz ponderado (costo = %g, H(d) = %.3f)"
        % (serie[0]["a_estrella"], serie[0]["costo_voraz"], serie[0]["H_d"]),
    )
    partes.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#fbfbfb" stroke="#cccccc"/>'
                  % (left, top, p1x - p0x, p0y - top))

    for k in range(6):
        vx = xmin + (xmax - xmin) * k / 5.0
        px = _escala_lin(vx, xmin, xmax, p0x, p1x)
        partes.append(_linea(px, p0y, px, p1y, "#e5e7eb", 1.0))
        partes.append(_texto(px, p0y + 18, "%d" % round(vx), 11, "middle", "#555555"))

        vy = ymax * k / 5.0
        py = _escala_lin(vy, ymin, ymax, p0y, p1y)
        partes.append(_linea(p0x, py, p1x, py, "#e5e7eb", 1.0))
        partes.append(_texto(p0x - 10, py + 4, "%.1f" % vy, 11, "end", "#555555"))

    partes.append(_linea(p0x, p0y, p1x, p0y, "#888888", 1.2))
    partes.append(_linea(p0x, p0y, p0x, p1y, "#888888", 1.2))
    partes.append(_texto((p0x + p1x) / 2, 548, "Presupuesto conjunto B", 13, "middle"))
    partes.append(_texto(24, (p0y + p1y) / 2, "Pérdida de ahorro (unidades de tiempo)", 13, "middle", rotar=True))

    # Cota teorica
    c_teo = [(_escala_lin(b, xmin, xmax, p0x, p1x), _escala_lin(c, ymin, ymax, p0y, p1y))
             for b, c in zip(bs, cotas)]
    for (x1, y1), (x2, y2) in zip(c_teo, c_teo[1:]):
        partes.append(_linea(x1, y1, x2, y2, COLORES["cota_teorica"], 2.2, "7 5"))
    for x, y in c_teo:
        partes.append('<circle cx="%.2f" cy="%.2f" r="3.8" fill="%s"/>' % (x, y, COLORES["cota_teorica"]))

    # Perdida real
    c_real = [(_escala_lin(b, xmin, xmax, p0x, p1x), _escala_lin(r, ymin, ymax, p0y, p1y))
              for b, r in zip(bs, reales)]
    for (x1, y1), (x2, y2) in zip(c_real, c_real[1:]):
        partes.append(_linea(x1, y1, x2, y2, COLORES["perdida_real"], 2.4))
    for x, y in c_real:
        partes.append('<circle cx="%.2f" cy="%.2f" r="4.5" fill="%s" stroke="#ffffff" stroke-width="1.3"/>'
                      % (x, y, COLORES["perdida_real"]))

    partes.append(_linea(p0x + 16, top + 20, p0x + 44, top + 20, COLORES["cota_teorica"], 2.2, "7 5"))
    partes.append(_texto(p0x + 52, top + 24, "Cota superior teórica de pérdida (por H(d))", 12))
    partes.append(_linea(p0x + 16, top + 42, p0x + 44, top + 42, COLORES["perdida_real"], 2.4))
    partes.append(_texto(p0x + 52, top + 46, "Pérdida real medida (ahorro óptimo − ahorro con voraz)", 12))

    partes.append("</svg>")
    destino.write_text("\n".join(partes) + "\n", encoding="utf-8")


def figura_v2_perdida_profesora(filas_v2: Sequence[dict], destino: Path) -> None:
    """Dibuja perdida real vs cota teorica del caso de la profesora en sus dos versiones.

    Cuatro series: por version de la auditoria (solo completas y con parciales),
    la perdida real (linea continua) y la cota teorica por H(d) (linea discontinua).
    Si no hay filas del caso de la profesora, no se genera el archivo.
    """
    versiones = (
        ("caso_profesora_completas", COLORES["prof_completas"], "Solo completas"),
        ("caso_profesora_parciales", COLORES["prof_parciales"], "Con parciales"),
    )
    series = [(caso, color, nombre, [f for f in filas_v2 if f["caso"] == caso])
              for caso, color, nombre in versiones]
    series = [(caso, color, nombre, filas_caso) for caso, color, nombre, filas_caso in series if filas_caso]
    if not series:
        return

    left, right, top, bottom = 95, 35, 82, 82
    p0x, p1x = left, 900 - right
    p0y, p1y = 560 - bottom, top

    bs = [float(f["B"]) for _, _, _, filas_caso in series for f in filas_caso]
    valores = [float(v) for _, _, _, filas_caso in series for f in filas_caso
               for v in (f["perdida_real"], f["cota_teorica"])]
    xmin, xmax = min(bs) * 0.9, max(bs) * 1.05
    ymin, ymax = 0.0, max(valores + [1.0]) * 1.2

    partes = _svg_inicio(
        "Variante 2, caso de la profesora: pérdida real vs cota teórica barriendo B",
        "Las dos versiones de la auditoría; línea continua = pérdida real, discontinua = cota teórica",
    )
    partes.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#fbfbfb" stroke="#cccccc"/>'
                  % (left, top, p1x - p0x, p0y - top))

    for k in range(6):
        vx = xmin + (xmax - xmin) * k / 5.0
        px = _escala_lin(vx, xmin, xmax, p0x, p1x)
        partes.append(_linea(px, p0y, px, p1y, "#e5e7eb", 1.0))
        partes.append(_texto(px, p0y + 18, "%d" % round(vx), 11, "middle", "#555555"))

        vy = ymax * k / 5.0
        py = _escala_lin(vy, ymin, ymax, p0y, p1y)
        partes.append(_linea(p0x, py, p1x, py, "#e5e7eb", 1.0))
        partes.append(_texto(p0x - 10, py + 4, "%.1f" % vy, 11, "end", "#555555"))

    partes.append(_linea(p0x, p0y, p1x, p0y, "#888888", 1.2))
    partes.append(_linea(p0x, p0y, p0x, p1y, "#888888", 1.2))
    partes.append(_texto((p0x + p1x) / 2, 548, "Presupuesto conjunto B", 13, "middle"))
    partes.append(_texto(24, (p0y + p1y) / 2, "Pérdida de ahorro (unidades de tiempo)", 13, "middle", rotar=True))

    idx_leg = 0
    leg_x, leg_y = p0x + 420, top + 175      # zona libre entre las cotas (arriba) y las pérdidas (abajo)
    for _, color, nombre, filas_caso in series:
        bs_c = [float(f["B"]) for f in filas_caso]
        cotas = [float(f["cota_teorica"]) for f in filas_caso]
        reales = [float(f["perdida_real"]) for f in filas_caso]

        c_teo = [(_escala_lin(b, xmin, xmax, p0x, p1x), _escala_lin(c, ymin, ymax, p0y, p1y))
                 for b, c in zip(bs_c, cotas)]
        for (x1, y1), (x2, y2) in zip(c_teo, c_teo[1:]):
            partes.append(_linea(x1, y1, x2, y2, color, 2.2, "7 5"))

        c_real = [(_escala_lin(b, xmin, xmax, p0x, p1x), _escala_lin(r, ymin, ymax, p0y, p1y))
                  for b, r in zip(bs_c, reales)]
        for (x1, y1), (x2, y2) in zip(c_real, c_real[1:]):
            partes.append(_linea(x1, y1, x2, y2, color, 2.4))
        for x, y in c_real:
            partes.append('<circle cx="%.2f" cy="%.2f" r="4.5" fill="%s" stroke="#ffffff" stroke-width="1.3"/>'
                          % (x, y, color))

        partes.append(_linea(leg_x, leg_y + 22 * idx_leg, leg_x + 28, leg_y + 22 * idx_leg, color, 2.4))
        partes.append(_texto(leg_x + 36, leg_y + 4 + 22 * idx_leg, "%s: pérdida real" % nombre, 12))
        idx_leg += 1
        partes.append(_linea(leg_x, leg_y + 22 * idx_leg, leg_x + 28, leg_y + 22 * idx_leg, color, 2.2, "7 5"))
        partes.append(_texto(leg_x + 36, leg_y + 4 + 22 * idx_leg, "%s: cota teórica" % nombre, 12))
        idx_leg += 1

    partes.append("</svg>")
    destino.write_text("\n".join(partes) + "\n", encoding="utf-8")


# --------------------------------------------------------------- salidas

def _escribir_csv(filas: Sequence[dict], destino: Path) -> None:
    if not filas:
        return
    campos = list(filas[0].keys())
    with destino.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)


def _exportar_json_mediciones(
    filas_n: Sequence[dict],
    filas_b: Sequence[dict],
    filas_v2: Sequence[dict],
    filas_v2_tiempo: Sequence[dict],
    carpeta: Path,
    semilla: int,
) -> None:
    """Guarda los JSON de mediciones (con version del codigo) y los registra en indice.json."""
    archivos = {
        "parte1_tiempo_vs_n.json": {
            "algoritmo": "DP_Parte1_vs_n",
            "semilla": semilla,
            "parametro_fijo": {"B": B_FIJO},
            "puntos": [
                {"tamano": f["n"], "tiempo_s": f["tiempo_s"], "valor_teorico": f["trabajo"], "cociente": f["cociente"]}
                for f in filas_n
            ],
        },
        "parte1_tiempo_vs_B.json": {
            "algoritmo": "DP_Parte1_vs_B",
            "semilla": semilla,
            "parametro_fijo": {"n": N_FIJO},
            "puntos": [
                {"tamano": f["B"], "tiempo_s": f["tiempo_s"], "valor_teorico": f["trabajo"], "cociente": f["cociente"]}
                for f in filas_b
            ],
        },
        "variante2_perdida_vs_B.json": {
            "algoritmo": "Variante2_Presupuesto_Conjunto",
            "semilla": semilla,
            "puntos": filas_v2,
        },
        "variante2_tiempo.json": {
            "algoritmo": "Variante2_a_estrella_y_DP",
            "semilla": semilla,
            "puntos": list(filas_v2_tiempo),
        },
    }
    for nombre, contenido in archivos.items():
        guardar(carpeta, nombre, contenido)

def _escribir_html(
    filas_n: Sequence[dict],
    filas_b: Sequence[dict],
    filas_v2: Sequence[dict],
    filas_v2_tiempo: Sequence[dict],
    destino: Path,
) -> None:
    tr_v2_tiempo = "\n".join(
        "<tr><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%g</td><td>%d</td><td>%.6f</td><td>%.3e</td><td>%s</td><td>%s</td></tr>"
        % (f["familia"], f["n"], f["q"], f["r"], f["B"], f["a_estrella"], f["valor_teorico"], f["tiempo_s"], f["cociente"],
           f["transiciones"] or "—", "%.3e" % f["tiempo_por_transicion"] if f["transiciones"] else "—")
        for f in filas_v2_tiempo
    )
    filas_v2_sint = [f for f in filas_v2 if f["caso"] == "sintetico_brecha"]
    filas_v2_prof = [f for f in filas_v2 if f["caso"].startswith("caso_profesora_")]
    tr_n = "\n".join(
        "<tr><td>%d</td><td>%d</td><td>%d</td><td>%.6f</td><td>%.3e</td></tr>"
        % (f["n"], f["B"], f["trabajo"], f["tiempo_s"], f["cociente"])
        for f in filas_n
    )
    tr_b = "\n".join(
        "<tr><td>%d</td><td>%d</td><td>%d</td><td>%.6f</td><td>%.3e</td></tr>"
        % (f["n"], f["B"], f["trabajo"], f["tiempo_s"], f["cociente"])
        for f in filas_b
    )
    tr_v2 = "\n".join(
        "<tr><td>%d</td><td>%g</td><td>%g</td><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td></tr>"
        % (
            f["B"], f["a_estrella"], f["costo_voraz"],
            "sí" if f["hay_solucion_voraz"] else "NO (excede B)",
            f["ahorro_exacto"], f["ahorro_con_voraz"], f["perdida_real"], f["cota_teorica"],
        )
        for f in filas_v2_sint
    )
    tr_v2_prof = "\n".join(
        "<tr><td>%s</td><td>%d</td><td>%g</td><td>%g</td><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td></tr>"
        % (
            f["caso"], f["B"], f["a_estrella"], f["costo_voraz"],
            "sí" if f["hay_solucion_voraz"] else "NO (excede B)",
            f["ahorro_exacto"], f["ahorro_con_voraz"], f["perdida_real"], f["cota_teorica"],
        )
        for f in filas_v2_prof
    )
    seccion_prof = ""
    if filas_v2_prof:
        seccion_prof = """
<h2>5. Variante 2, caso de la profesora: pérdida real vs cota teórica (completas y parciales)</h2>
<table><tr><th>Caso</th><th>B</th><th>a*</th><th>Costo voraz</th><th>¿Voraz cabe?</th><th>Ahorro óptimo</th><th>Ahorro voraz</th><th>Pérdida real</th><th>Cota teórica</th></tr>__TR_V2_PROF__</table>
<img src="figura_v2_perdida_profesora.svg" alt="Variante 2, caso de la profesora: pérdida real vs cota teórica">"""
    html = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Parte 1 y Variante 2: gráficas</title>
<style>
body{font-family:system-ui,sans-serif;margin:24px;color:#1f2937;background:#fff}
h1{font-size:22px} h2{font-size:17px;margin-top:28px}
table{border-collapse:collapse;margin:10px 0 18px;font-size:13px}
th,td{border:1px solid #d1d5db;padding:5px 8px;text-align:right}
th{background:#f3f4f6}
img{max-width:100%;border:1px solid #e5e7eb;margin:8px 0 18px}
</style></head><body>
<h1>Parte 1 y Variante 2 — Datos y Figuras (Integrante 1)</h1>
<h2>1. Parte 1: Tiempo de la DP frente a n (B = __B_FIJO__ fijo)</h2>
<table><tr><th>n</th><th>B</th><th>n · B</th><th>Tiempo mediana (s)</th><th>T / (n · B)</th></tr>__TR_N__</table>
<img src="figura_p1_tiempo_n.svg" alt="Tiempo DP vs n">
<h2>2. Parte 1: Tiempo de la DP frente a B (n = __N_FIJO__ fijo)</h2>
<table><tr><th>n</th><th>B</th><th>n · B</th><th>Tiempo mediana (s)</th><th>T / (n · B)</th></tr>__TR_B__</table>
<img src="figura_p1_tiempo_B.svg" alt="Tiempo DP vs B">
<h2>3. Parte 1: Cociente T_medido / (n · B)</h2>
<img src="figura_p1_cociente.svg" alt="Cociente T / (n * B)">
<h2>4. Variante 2: Pérdida real vs cota teórica barriendo B</h2>
<table><tr><th>B</th><th>a*</th><th>Costo voraz</th><th>¿Voraz cabe?</th><th>Ahorro óptimo</th><th>Ahorro voraz</th><th>Pérdida real</th><th>Cota teórica</th></tr>__TR_V2__</table>
<img src="figura_v2_perdida_B.svg" alt="Variante 2 pérdida real vs cota teórica">
__SECCION_PROF__
<h2>6. Variante 2: tiempo medido frente a T(n, r, q, B)</h2>
<table><tr><th>Barrido</th><th>n</th><th>q</th><th>r</th><th>B</th><th>a*</th><th>Valor teórico</th><th>Tiempo mediana (s)</th><th>Tiempo / teórico</th><th>Transiciones reales</th><th>Tiempo / transición</th></tr>__TR_V2_TIEMPO__</table>
</body></html>"""
    html = (
        html.replace("__B_FIJO__", str(B_FIJO))
        .replace("__N_FIJO__", str(N_FIJO))
        .replace("__TR_N__", tr_n)
        .replace("__TR_B__", tr_b)
        .replace("__TR_V2__", tr_v2)
        .replace("__SECCION_PROF__", seccion_prof)
        .replace("__TR_V2_TIEMPO__", tr_v2_tiempo)
        .replace("__TR_V2_PROF__", tr_v2_prof)
    )
    destino.write_text(html, encoding="utf-8")

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Genera datos y figuras de la Parte 1 y Variante 2.")
    ap.add_argument("--semilla", type=int, default=2026)
    ap.add_argument("--salida", type=Path, default=SALIDA_DEFAULT)
    ap.add_argument("--mediciones", type=Path, default=MEDICIONES_DEFAULT)
    args = ap.parse_args(argv)

    args.salida.mkdir(parents=True, exist_ok=True)
    filas_n = medir_parte1_vs_n(args.semilla)
    filas_b = medir_parte1_vs_b(args.semilla)
    filas_v2 = medir_variante2_barrido_B(args.semilla)
    filas_v2_tiempo = medir_variante2_tiempo(args.semilla)

    _escribir_csv(filas_n, args.salida / "parte1_tiempo_n.csv")
    _escribir_csv(filas_b, args.salida / "parte1_tiempo_B.csv")
    _escribir_csv(filas_v2, args.salida / "variante2_perdida_B.csv")
    _escribir_csv(filas_v2_tiempo, args.salida / "variante2_tiempo.csv")

    figura_lineal_con_teorica(
        filas_n, "n",
        "Parte 1: Tiempo de la DP frente al número de etapas (n)",
        "Mediana de %d corridas con B = %d fijo y semilla %d" % (REPETICIONES, B_FIJO, args.semilla),
        "Número de etapas (n)",
        COLORES["barrido_n"],
        "Tiempo medido DP (B = %d)" % B_FIJO,
        args.salida / "figura_p1_tiempo_n.svg",
    )
    figura_lineal_con_teorica(
        filas_b, "B",
        "Parte 1: Tiempo de la DP frente al presupuesto (B)",
        "Mediana de %d corridas con n = %d fijo y semilla %d" % (REPETICIONES, N_FIJO, args.semilla),
        "Presupuesto entero (B)",
        COLORES["barrido_b"],
        "Tiempo medido DP (n = %d)" % N_FIJO,
        args.salida / "figura_p1_tiempo_B.svg",
    )
    figura_cociente(filas_n, filas_b, args.salida / "figura_p1_cociente.svg")
    figura_variante2_perdida(filas_v2, args.salida / "figura_v2_perdida_B.svg")
    figura_v2_perdida_profesora(filas_v2, args.salida / "figura_v2_perdida_profesora.svg")

    _exportar_json_mediciones(filas_n, filas_b, filas_v2, filas_v2_tiempo, args.mediciones, args.semilla)
    _escribir_html(filas_n, filas_b, filas_v2, filas_v2_tiempo, args.salida / "vista_previa.html")
    print("Listo: gráficas y datos generados en %s y %s" % (args.salida, args.mediciones))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())