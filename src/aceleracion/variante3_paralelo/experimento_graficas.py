#!/usr/bin/env python3
"""Datos y figuras de la Variante 3 (DAG): tiempos del exacto y de la heurística,
y comparación de calidad contra el óptimo.

Genera, con semilla fija (por defecto 2026) y la mediana de 7 repeticiones:

  1. Tiempo del exacto para n en (8, 10, 12, 14, 16, 18), densidad 0.3, contra el
     trabajo teórico 2^n * (n + m). Cociente tiempo/trabajo.
  2. Tiempo de la heurística para n en (50, 100, 200, 400, 800), densidad 0.1,
     contra el trabajo teórico n * (n + m). Cociente y número de pasos real.
  3. Comparación exacto vs heurística en las mismas instancias: n en (6, 8, 10, 12, 14)
     con 200 instancias por n. Porcentaje en que la heurística llega a la duración
     óptima, razón media y máxima duración_heurística/duración_óptima, y tiempo
     mediano de cada algoritmo (una medición por instancia, mediana entre instancias).

Salidas en --salida (por defecto pruebas/resultados_propios/parte3_graficas):
  tiempos_exacto.csv, tiempos_heuristica.csv, brecha.csv,
  figura_v3_exacto.svg, figura_v3_heuristica.svg, figura_v3_comparacion.svg,
  figura_v3_brecha.svg y vista_previa.html.

Salidas en --mediciones (por defecto resultados/mediciones), vía registro_mediciones:
  v3_exacto.json, v3_heuristica.json y v3_brecha.json.

Instancias (notación del proyecto): t_i en [5, 30], c_i en [1, 15], d_i en [1, t_i],
DAG con generar_dag(n, densidad, semilla) y B = mitad de la suma de los c_i.

Uso (desde la raíz del proyecto):

    python3 src/aceleracion/variante3_paralelo/experimento_graficas.py
    python3 src/aceleracion/variante3_paralelo/experimento_graficas.py --rapido

El script no cambia ningún algoritmo: usa `exacto`, `heuristica` y
`generador_dag.generar_dag` tal como están, con time.perf_counter().
"""

import argparse
import csv
import gc
import math
import random
import statistics
import sys
import time
from pathlib import Path
from typing import List, Sequence, Tuple

SRC = Path(__file__).resolve().parents[2]
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from aceleracion.variante3_paralelo.exacto import exacto                                    # noqa: E402
from aceleracion.variante3_paralelo.generador_dag import generar_dag                         # noqa: E402
from aceleracion.variante3_paralelo.heuristica import heuristica                            # noqa: E402

SALIDA = Path("pruebas/resultados_propios/parte3_graficas")
MEDICIONES = Path("resultados/mediciones")

SEMILLA = 2026
REPETICIONES = 7

TAMANOS_EXACTO = (8, 10, 12, 14, 16, 18)
TAMANOS_HEURISTICA = (50, 100, 200, 400, 800)
TAMANOS_COMPARACION = (6, 8, 10, 12, 14)
INSTANCIAS_COMPARACION = 200
DENSIDAD_EXACTO = 0.3
DENSIDAD_HEURISTICA = 0.1
DENSIDAD_COMPARACION = 0.3

# Versión --rapido: tamaños y cantidades reducidos, solo para probar el script.
RAPIDO_EXACTO = (8, 10)
RAPIDO_HEURISTICA = (50, 100)
RAPIDO_COMPARACION = (6, 8)
RAPIDO_INSTANCIAS = 10
RAPIDO_REPETICIONES = 3

COLORES = {
    "exacto": "#2F6DB2",
    "heuristica": "#3A7D44",
    "referencia": "#777777",
    "porcentaje": "#2F6DB2",
    "razon": "#C0392B",
}


# ---------------------------------------------------------------- instancias

def instancia(n: int, densidad: float, semilla: int) -> Tuple[List[int], List[int], List[int], list, int]:
    """Instancia aleatoria de la Variante 3 con los rangos del experimento.

    t_i en [5, 30], c_i en [1, 15], d_i en [1, t_i], DAG con `generar_dag` y
    B = mitad de la suma de los c_i. Misma semilla = misma instancia.
    """
    aristas = generar_dag(n, densidad, semilla)
    rng = random.Random(semilla)
    t = [rng.randint(5, 30) for _ in range(n)]
    c = [rng.randint(1, 15) for _ in range(n)]
    d = [rng.randint(1, ti) for ti in t]
    B = sum(c) // 2
    return t, c, d, aristas, B


# ------------------------------------------------------------------- tiempos

def medir(medible, repeticiones: int) -> float:
    """Mediana de `repeticiones` corridas de `medible()` con time.perf_counter()."""
    gc.collect()
    tiempos = []
    for _ in range(repeticiones):
        t0 = time.perf_counter()
        medible()
        tiempos.append(time.perf_counter() - t0)
    return statistics.median(tiempos)


def tiempos_exacto(semilla: int, tamanos: Sequence[int], repeticiones: int) -> List[dict]:
    """Tiempo del exacto contra el trabajo teórico 2^n * (n + m)."""
    filas: List[dict] = []
    for n in tamanos:
        t, c, d, aristas, B = instancia(n, DENSIDAD_EXACTO, semilla + n)
        m = len(aristas)
        tiempo = medir(lambda: exacto(t, c, d, aristas, B), repeticiones)
        trabajo = (2 ** n) * (n + m)
        filas.append({
            "n": n,
            "m": m,
            "tiempo_s": tiempo,
            "valor_teorico": trabajo,
            "cociente": tiempo / trabajo,
        })
        print("  exacto n = %d (m = %d): %.6f s" % (n, m, tiempo), file=sys.stderr, flush=True)
    return filas


def tiempos_heuristica(semilla: int, tamanos: Sequence[int], repeticiones: int) -> List[dict]:
    """Tiempo de la heurística contra el trabajo teórico n * (n + m)."""
    filas: List[dict] = []
    for n in tamanos:
        t, c, d, aristas, B = instancia(n, DENSIDAD_HEURISTICA, semilla + n)
        m = len(aristas)
        pasos = 0

        def correr():
            nonlocal pasos
            _, _, _, p = heuristica(t, c, d, aristas, B)
            pasos = len(p)

        tiempo = medir(correr, repeticiones)
        trabajo = n * (n + m)
        filas.append({
            "n": n,
            "m": m,
            "pasos": pasos,
            "tiempo_s": tiempo,
            "valor_teorico": trabajo,
            "cociente": tiempo / trabajo,
        })
        print("  heurística n = %d (m = %d): %.6f s, %d pasos"
              % (n, m, tiempo, pasos), file=sys.stderr, flush=True)
    return filas


# -------------------------------------------------------------- comparación

def comparar(semilla: int, tamanos: Sequence[int], cantidad: int) -> List[dict]:
    """Exacto vs heurística en las mismas instancias: brecha y tiempos medianos.

    Por instancia se corre cada algoritmo UNA vez (tiempo) y se comparan las
    duraciones. La mediana de tiempos se toma sobre las instancias de cada n.
    """
    filas: List[dict] = []
    for n in tamanos:
        optimas = 0
        razones: List[float] = []
        tiempos_e: List[float] = []
        tiempos_h: List[float] = []
        for k in range(cantidad):
            t, c, d, aristas, B = instancia(n, DENSIDAD_COMPARACION, semilla + 1000 * n + k)
            t0 = time.perf_counter()
            duracion_e = exacto(t, c, d, aristas, B)[1]
            tiempos_e.append(time.perf_counter() - t0)

            t0 = time.perf_counter()
            duracion_h = heuristica(t, c, d, aristas, B)[1]
            tiempos_h.append(time.perf_counter() - t0)

            # El exacto es óptimo: si la heurística lograra menos duración, hay un error y se detiene.
            if duracion_h < duracion_e:
                raise AssertionError("n = %d, instancia %d: la heurística (%d) mejora al exacto (%d)"
                                     % (n, k, duracion_h, duracion_e))
            if duracion_e == 0:
                if duracion_h != 0:
                    raise AssertionError("n = %d, instancia %d: duración óptima 0 y la razón no está definida" % (n, k))
                razon = 1.0
            else:
                razon = duracion_h / duracion_e
            optimas += razon <= 1.0 + 1e-12
            razones.append(razon)
        filas.append({
            "n": n,
            "instancias": cantidad,
            "porcentaje_optimo": 100.0 * optimas / cantidad,
            "razon_media": sum(razones) / len(razones),
            "razon_maxima": max(razones),
            "tiempo_exacto_s": statistics.median(tiempos_e),
            "tiempo_heuristica_s": statistics.median(tiempos_h),
        })
        print("  comparación n = %d: óptimas %.1f%%, razón máxima %.3f"
              % (n, filas[-1]["porcentaje_optimo"], filas[-1]["razon_maxima"]),
              file=sys.stderr, flush=True)
    return filas


# --------------------------------------------------------------------- SVG
# Ayudantes de dibujo con el mismo estilo de src/auditoria/base/experimento_graficas.py.

def _esc(texto: str) -> str:
    return (texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def _svg_inicio(titulo: str, subtitulo: str) -> List[str]:
    return [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1120" '
        'viewBox="0 0 900 560">',
        '<rect width="900" height="560" fill="#ffffff"/>',
        '<text x="450" y="30" text-anchor="middle" font-family="DejaVu Sans, sans-serif" '
        'font-size="19" font-weight="bold" fill="#1f2937">%s</text>' % _esc(titulo),
        '<text x="450" y="52" text-anchor="middle" font-family="DejaVu Sans, sans-serif" '
        'font-size="13" fill="#555555">%s</text>' % _esc(subtitulo),
    ]


def _svg_fin() -> List[str]:
    return ["</svg>"]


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


def _escala_log(valor: float, minimo: float, maximo: float, p0: float, p1: float) -> float:
    if valor <= 0:
        valor = minimo
    t = (math.log10(valor) - math.log10(minimo)) / (math.log10(maximo) - math.log10(minimo))
    return p0 + t * (p1 - p0)


def _escala_lineal(valor: float, minimo: float, maximo: float, p0: float, p1: float) -> float:
    t = (valor - minimo) / (maximo - minimo) if maximo != minimo else 0.5
    return p0 + t * (p1 - p0)


def _ticks_log(minimo: float, maximo: float) -> List[float]:
    inicio = math.floor(math.log10(minimo))
    fin = math.ceil(math.log10(maximo))
    return [10.0 ** k for k in range(inicio, fin + 1) if minimo * 0.999 <= 10.0 ** k <= maximo * 1.001]


def _etiqueta_log(valor: float) -> str:
    exponente = int(round(math.log10(valor)))
    if exponente == 0:
        return "1"
    if exponente == 1:
        return "10"
    if exponente == 2:
        return "100"
    if exponente == -1:
        return "0,1"
    if exponente == -2:
        return "0,01"
    if exponente == -3:
        return "0,001"
    return "10^%d" % exponente


def _fmt_decimal(valor: float, cifras: int = 6) -> str:
    return ("%." + str(cifras) + "f") % valor


def _fmt_entero(valor: float) -> str:
    return "{:,}".format(int(valor)).replace(",", ".")


def _ajuste_potencial(filas: Sequence[dict]) -> Tuple[float, float]:
    """Ajuste por mínimos cuadrados log10(t) = a + b log10(trabajo). Devuelve (a, b)."""
    xs = [math.log10(f["valor_teorico"]) for f in filas]
    ys = [math.log10(max(f["tiempo_s"] * 1000.0, 1e-9)) for f in filas]
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    b = num / den if den else 1.0
    a = my - b * mx
    return a, b


def figura_trabajo(filas: Sequence[dict], destino: Path, titulo: str, subtitulo: str,
                   eje_x: str, color: str) -> None:
    """SVG de tiempo contra trabajo teórico, ejes logarítmicos y recta ajustada.

    La recta c · trabajo se ajusta por mínimos cuadrados en escala logarítmica
    y sirve de referencia del crecimiento del tiempo frente al trabajo.
    """
    left, right, top, bottom = 95, 30, 82, 82
    p0x, p1x = left, 900 - right
    p0y, p1y = 560 - bottom, top
    trabajos = [f["valor_teorico"] for f in filas]
    tiempos = [max(f["tiempo_s"] * 1000.0, 1e-6) for f in filas]
    xmin, xmax = min(trabajos) * 0.75, max(trabajos) * 2.0
    ymin, ymax = min(tiempos) * 0.55, max(tiempos) * 1.8
    partes = _svg_inicio(titulo, subtitulo)
    partes.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#fbfbfb" stroke="#cccccc"/>'
                  % (left, top, p1x - p0x, p0y - top))

    for tick in _ticks_log(xmin, xmax):
        x = _escala_log(tick, xmin, xmax, p0x, p1x)
        partes.append(_linea(x, p0y, x, p1y, "#e5e7eb", 1.0))
        partes.append(_texto(x, p0y + 18, _etiqueta_log(tick), 11, "middle", "#555555"))
    for tick in _ticks_log(ymin, ymax):
        y = _escala_log(tick, ymin, ymax, p0y, p1y)
        partes.append(_linea(p0x, y, p1x, y, "#e5e7eb", 1.0))
        partes.append(_texto(p0x - 10, y + 4, _etiqueta_log(tick), 11, "end", "#555555"))

    partes.append(_linea(p0x, p0y, p1x, p0y, "#888888", 1.2))
    partes.append(_linea(p0x, p0y, p0x, p1y, "#888888", 1.2))
    partes.append(_texto((p0x + p1x) / 2, 548, eje_x, 13, "middle"))
    partes.append(_texto(24, (p0y + p1y) / 2, "Tiempo (ms)", 13, "middle", rotar=True))

    coords = [(_escala_log(f["valor_teorico"], xmin, xmax, p0x, p1x),
               _escala_log(max(f["tiempo_s"] * 1000.0, 1e-6), ymin, ymax, p0y, p1y)) for f in filas]
    for (x1, y1), (x2, y2) in zip(coords, coords[1:]):
        partes.append(_linea(x1, y1, x2, y2, color, 2.0))
    for f, (x, y) in zip(filas, coords):
        partes.append('<circle cx="%.2f" cy="%.2f" r="4.2" fill="%s" stroke="#ffffff" '
                      'stroke-width="1.2"/>' % (x, y, color))
        partes.append(_texto(x, y - 10, "n = %d" % f["n"], 10, "middle", "#555555"))

    a, b = _ajuste_potencial(filas)
    x_ref1, x_ref2 = xmin * 1.5, xmax / 1.5
    y_ref1 = 10 ** (a + b * math.log10(x_ref1))
    y_ref2 = 10 ** (a + b * math.log10(x_ref2))
    partes.append(_linea(_escala_log(x_ref1, xmin, xmax, p0x, p1x),
                         _escala_log(y_ref1, ymin, ymax, p0y, p1y),
                         _escala_log(x_ref2, xmin, xmax, p0x, p1x),
                         _escala_log(y_ref2, ymin, ymax, p0y, p1y),
                         COLORES["referencia"], 1.8, "6 4"))
    partes.append(_texto(p1x - 8, p0y - 12,
                         "Ajuste: pendiente %s" % (("%.2f" % b).replace(".", ",")),
                         11, "end", "#555555"))
    partes += _svg_fin()
    destino.write_text("\n".join(partes) + "\n", encoding="utf-8")


def figura_comparacion(filas: Sequence[dict], destino: Path) -> None:
    """SVG del tiempo mediano del exacto y de la heurística contra n (eje y logarítmico)."""
    left, right, top, bottom = 95, 30, 82, 82
    p0x, p1x = left, 900 - right
    p0y, p1y = 560 - bottom, top
    ns = [f["n"] for f in filas]
    tiempos = [max(f["tiempo_exacto_s"] * 1000.0, 1e-6) for f in filas] \
        + [max(f["tiempo_heuristica_s"] * 1000.0, 1e-6) for f in filas]
    xmin, xmax = min(ns) * 0.8, max(ns) * 1.25
    ymin, ymax = min(tiempos) * 0.45, max(tiempos) * 2.2
    partes = _svg_inicio(
        "Tiempo mediano: exacto contra heurística",
        "Mismas instancias para ambos (densidad 0,3); una medición por instancia y mediana entre instancias; eje y logarítmico",
    )
    partes.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#fbfbfb" stroke="#cccccc"/>'
                  % (left, top, p1x - p0x, p0y - top))

    for tick in _ticks_log(ymin, ymax):
        y = _escala_log(tick, ymin, ymax, p0y, p1y)
        partes.append(_linea(p0x, y, p1x, y, "#e5e7eb", 1.0))
        partes.append(_texto(p0x - 10, y + 4, _etiqueta_log(tick), 11, "end", "#555555"))
    for n in ns:
        x = _escala_lineal(n, xmin, xmax, p0x, p1x)
        partes.append(_linea(x, p0y, x, p1y, "#e5e7eb", 1.0))
        partes.append(_texto(x, p0y + 18, str(n), 11, "middle", "#555555"))

    partes.append(_linea(p0x, p0y, p1x, p0y, "#888888", 1.2))
    partes.append(_linea(p0x, p0y, p0x, p1y, "#888888", 1.2))
    partes.append(_texto((p0x + p1x) / 2, 548, "Número de etapas n", 13, "middle"))
    partes.append(_texto(24, (p0y + p1y) / 2, "Tiempo mediano (ms)", 13, "middle", rotar=True))

    for clave, nombre, color, desplazamiento in (
            ("tiempo_exacto_s", "Exacto — 2^n · (n + m)", COLORES["exacto"], 0),
            ("tiempo_heuristica_s", "Heurística — n · (n + m)", COLORES["heuristica"], 1)):
        coords = [(_escala_lineal(f["n"], xmin, xmax, p0x, p1x),
                   _escala_log(max(f[clave] * 1000.0, 1e-6), ymin, ymax, p0y, p1y)) for f in filas]
        for (x1, y1), (x2, y2) in zip(coords, coords[1:]):
            partes.append(_linea(x1, y1, x2, y2, color, 2.0))
        for x, y in coords:
            partes.append('<circle cx="%.2f" cy="%.2f" r="4.2" fill="%s" stroke="#ffffff" '
                          'stroke-width="1.2"/>' % (x, y, color))
        # Leyenda en la esquina superior derecha, lejos de los datos.
        ly = p1y + 16 + 22 * desplazamiento
        partes.append(_linea(p1x - 186, ly, p1x - 158, ly, color, 2.4))
        partes.append(_texto(p1x - 152, ly + 4, nombre, 12))
    partes += _svg_fin()
    destino.write_text("\n".join(partes) + "\n", encoding="utf-8")


def figura_brecha(filas: Sequence[dict], destino: Path) -> None:
    """Dos paneles: porcentaje de instancias en que la heurística es óptima y razón máxima, por n."""
    partes = _svg_inicio("Brecha de la heurística frente al óptimo",
                         "%d instancias por tamaño; razón = duración de la heurística / duración óptima"
                         % filas[0]["instancias"])
    razon_tope = max(1.05, max(f["razon_maxima"] for f in filas) * 1.08)
    paneles = (
        (70, 430, "porcentaje_optimo", 0.0, 100.0, "% de instancias con duración óptima",
         COLORES["porcentaje"], lambda v: ("%.1f %%" % v).replace(".", ","), lambda v: "%d %%" % round(v)),
        (520, 880, "razon_maxima", 1.0, razon_tope, "Razón máxima (1 = óptimo)",
         COLORES["razon"], lambda v: ("%.3f" % v).replace(".", ","), lambda v: ("%.2f" % v).replace(".", ",")),
    )
    arriba, abajo = 110.0, 480.0
    for x0, x1, clave, vmin, vmax, titulo, color, valor_txt, eje_txt in paneles:
        partes.append(_texto((x0 + x1) / 2, 90, titulo, 13, "middle", negrita=True))
        for k in range(5):
            v = vmin + (vmax - vmin) * k / 4.0
            y = _escala_lineal(v, vmin, vmax, abajo, arriba)
            partes.append(_linea(x0, y, x1, y, "#e5e7eb", 1.0))
            partes.append(_texto(x0 - 8, y + 4, eje_txt(v), 11, "end", "#555555"))
        paso = (x1 - x0) / float(len(filas))
        for k, f in enumerate(filas):
            centro = x0 + paso * (k + 0.5)
            y = _escala_lineal(f[clave], vmin, vmax, abajo, arriba)
            partes.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s"/>'
                          % (centro - paso * 0.3, y, paso * 0.6, abajo - y, color))
            partes.append(_texto(centro, y - 6, valor_txt(f[clave]), 11, "middle", color, True))
            partes.append(_texto(centro, abajo + 18, "%d" % f["n"], 12, "middle", "#555555"))
        partes.append(_linea(x0, abajo, x1, abajo, "#888888", 1.2))
        partes.append(_texto((x0 + x1) / 2, abajo + 42, "Número de etapas n", 12, "middle"))
    partes += _svg_fin()
    destino.write_text("\n".join(partes) + "\n", encoding="utf-8")


# --------------------------------------------------------------- evidencia

def escribir_csv(filas: Sequence[dict], destino: Path, campos: Sequence[str]) -> None:
    with destino.open("w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        escritor.writeheader()
        for fila in filas:
            escritor.writerow({k: fila[k] for k in campos})


def escribir_vista_previa(filas_exacto: Sequence[dict], filas_heuristica: Sequence[dict],
                          filas_brecha: Sequence[dict], destino: Path) -> None:
    def fila_e(f):
        return ("<tr><td>%d</td><td>%d</td><td>%s</td><td>%.6f</td><td>%.3e</td></tr>"
                % (f["n"], f["m"], _fmt_entero(f["valor_teorico"]), f["tiempo_s"], f["cociente"]))

    def fila_h(f):
        return ("<tr><td>%d</td><td>%d</td><td>%d</td><td>%s</td><td>%.6f</td><td>%.3e</td></tr>"
                % (f["n"], f["m"], f["pasos"], _fmt_entero(f["valor_teorico"]),
                   f["tiempo_s"], f["cociente"]))

    def fila_b(f):
        return ("<tr><td>%d</td><td>%.1f%%</td><td>%.4f</td><td>%.4f</td><td>%s</td><td>%s</td></tr>"
                % (f["n"], f["porcentaje_optimo"], f["razon_media"], f["razon_maxima"],
                   _fmt_decimal(f["tiempo_exacto_s"]), _fmt_decimal(f["tiempo_heuristica_s"])))

    html = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Variante 3: gráficas</title>
<style>
body{font-family:system-ui,sans-serif;margin:24px;color:#1f2937;background:#fff}
h1{font-size:22px} h2{font-size:17px;margin-top:28px}
table{border-collapse:collapse;margin:10px 0 18px;font-size:13px}
th,td{border:1px solid #d1d5db;padding:5px 8px;text-align:right}
th{background:#f3f4f6} td:first-child,th:first-child{text-align:left}
img{max-width:100%;border:1px solid #e5e7eb;margin:8px 0 18px}
.nota{color:#555;font-size:13px}
</style></head><body>
<h1>Variante 3 — datos y figuras</h1>
<p class="nota">Generado por <code>src/aceleracion/variante3_paralelo/experimento_graficas.py</code>. Los tiempos dependen de la máquina.</p>
<h2>Tiempo del exacto contra 2^n · (n + m)</h2>
<table><tr><th>n</th><th>m</th><th>Trabajo teórico</th><th>Mediana (s)</th><th>Cociente</th></tr>
__EXACTO__</table>
<img src="figura_v3_exacto.svg" alt="Tiempo del exacto frente al trabajo teórico">
<h2>Tiempo de la heurística contra n · (n + m)</h2>
<table><tr><th>n</th><th>m</th><th>Pasos</th><th>Trabajo teórico</th><th>Mediana (s)</th><th>Cociente</th></tr>
__HEURISTICA__</table>
<img src="figura_v3_heuristica.svg" alt="Tiempo de la heurística frente al trabajo teórico">
<h2>Exacto contra heurística en las mismas instancias</h2>
<table><tr><th>n</th><th>% óptimas</th><th>Razón media</th><th>Razón máxima</th><th>Tiempo exacto (s)</th><th>Tiempo heurística (s)</th></tr>
__BRECHA__</table>
<img src="figura_v3_comparacion.svg" alt="Tiempo mediano del exacto y de la heurística">
<img src="figura_v3_brecha.svg" alt="Brecha de la heurística frente al óptimo">
</body></html>
"""
    html = (html.replace("__EXACTO__", "\n".join(fila_e(f) for f in filas_exacto))
            .replace("__HEURISTICA__", "\n".join(fila_h(f) for f in filas_heuristica))
            .replace("__BRECHA__", "\n".join(fila_b(f) for f in filas_brecha)))
    destino.write_text(html, encoding="utf-8")


# ----------------------------------------------------------------------- CLI

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Datos y figuras de la Variante 3 (exacto, heurística y brecha).")
    ap.add_argument("--semilla", type=int, default=SEMILLA)
    ap.add_argument("--salida", type=Path, default=SALIDA,
                    help="carpeta de CSV, SVG y HTML (por defecto %s)" % SALIDA)
    ap.add_argument("--mediciones", type=Path, default=MEDICIONES,
                    help="carpeta de los JSON de mediciones (por defecto %s)" % MEDICIONES)
    ap.add_argument("--rapido", action="store_true",
                    help="tamaños y cantidades reducidos, solo para probar el script")
    args = ap.parse_args(argv)

    if args.rapido:
        tamanos_exacto = RAPIDO_EXACTO
        tamanos_heuristica = RAPIDO_HEURISTICA
        tamanos_comparacion = RAPIDO_COMPARACION
        instancias = RAPIDO_INSTANCIAS
        repeticiones = RAPIDO_REPETICIONES
    else:
        tamanos_exacto = TAMANOS_EXACTO
        tamanos_heuristica = TAMANOS_HEURISTICA
        tamanos_comparacion = TAMANOS_COMPARACION
        instancias = INSTANCIAS_COMPARACION
        repeticiones = REPETICIONES

    salida = args.salida
    salida.mkdir(parents=True, exist_ok=True)
    args.mediciones.mkdir(parents=True, exist_ok=True)

    print("== Tiempos del exacto ==", file=sys.stderr)
    filas_exacto = tiempos_exacto(args.semilla, tamanos_exacto, repeticiones)
    escribir_csv(filas_exacto, salida / "tiempos_exacto.csv",
                 ("n", "m", "valor_teorico", "tiempo_s", "cociente"))
    figura_trabajo(filas_exacto, salida / "figura_v3_exacto.svg",
                   "Tiempo del exacto frente al trabajo 2^n · (n + m)",
                   "Mediana de %d corridas; densidad 0,3; ejes logarítmicos" % repeticiones,
                   "Trabajo teórico 2^n · (n + m)", COLORES["exacto"])

    print("== Tiempos de la heurística ==", file=sys.stderr)
    filas_heuristica = tiempos_heuristica(args.semilla, tamanos_heuristica, repeticiones)
    escribir_csv(filas_heuristica, salida / "tiempos_heuristica.csv",
                 ("n", "m", "pasos", "valor_teorico", "tiempo_s", "cociente"))
    figura_trabajo(filas_heuristica, salida / "figura_v3_heuristica.svg",
                   "Tiempo de la heurística frente al trabajo n · (n + m)",
                   "Mediana de %d corridas; densidad 0,1; ejes logarítmicos; pasos reales en el CSV" % repeticiones,
                   "Trabajo teórico n · (n + m)", COLORES["heuristica"])

    print("== Comparación exacto contra heurística ==", file=sys.stderr)
    filas_brecha = comparar(args.semilla, tamanos_comparacion, instancias)
    escribir_csv(filas_brecha, salida / "brecha.csv",
                 ("n", "instancias", "porcentaje_optimo", "razon_media", "razon_maxima",
                  "tiempo_exacto_s", "tiempo_heuristica_s"))
    figura_comparacion(filas_brecha, salida / "figura_v3_comparacion.svg")
    figura_brecha(filas_brecha, salida / "figura_v3_brecha.svg")

    # JSON de mediciones: `guardar` agrega la versión y actualiza indice.json
    # sin borrar los experimentos escritos por otros scripts.
    from registro_mediciones import guardar
    guardar(args.mediciones, "v3_exacto.json", {
        "algoritmo": "exacto",
        "semilla": args.semilla,
        "puntos": [dict(f, tamano=f["n"]) for f in filas_exacto],
    })
    guardar(args.mediciones, "v3_heuristica.json", {
        "algoritmo": "heuristica",
        "semilla": args.semilla,
        "puntos": [dict(f, tamano=f["n"]) for f in filas_heuristica],
    })
    guardar(args.mediciones, "v3_brecha.json", {
        "algoritmo": "exacto_vs_heuristica",
        "semilla": args.semilla,
        "puntos": filas_brecha,
    })

    escribir_vista_previa(filas_exacto, filas_heuristica, filas_brecha,
                          salida / "vista_previa.html")
    print("Listo: %s" % salida, file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
