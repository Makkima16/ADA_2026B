#!/usr/bin/env python3
"""Datos y figuras de la Parte 2: voraz, cota H(d) y tiempo.

Genera, con semilla fija:
  1. Las 9000 instancias de la Tabla 3 (3 familias x 3000) y guarda, por instancia,
     n, r, d, optimo, |J| del voraz, razon |J|/optimo y H(d).
  2. Tiempos del voraz en dos familias: aleatoria (n = r) y de peor caso
     (r = 2n - 1, cada S_j de tamano n y una categoria nueva por interaccion).
  3. Dos figuras SVG: tiempo contra n*r*min(n, r) y razon contra H(d).
  4. Una vista previa HTML y los CSV/JSON de evidencia.

Uso (desde la raiz del proyecto):

    python3 src/auditoria/experimento_graficas.py
    python3 src/auditoria/experimento_graficas.py --instancias 100 --sin-9000

Para pasar los SVG a PNG (Word no inserta SVG con el flujo actual del informe):

    soffice --headless --convert-to png --outdir pruebas/resultados_propios/parte2_graficas \\
        pruebas/resultados_propios/parte2_graficas/figura_tiempo.svg
    soffice --headless --convert-to png --outdir pruebas/resultados_propios/parte2_graficas \\
        pruebas/resultados_propios/parte2_graficas/figura_razon.svg

El script no cambia ningun algoritmo: usa `voraz`, `fuerza_bruta` y
`cota_aproximacion` de `auditoria.auditoria`.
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

SRC = Path(__file__).resolve().parents[1]
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from auditoria.auditoria import cota_aproximacion, fuerza_bruta, voraz          # noqa: E402
from auditoria.enfoques.comparacion.experimento import FAMILIAS, TAMANOS, instancia_aleatoria  # noqa: E402
from registro_mediciones import CARPETA as MEDICIONES, guardar, guardar_experimento, punto        # noqa: E402

SALIDA = Path("pruebas/resultados_propios/parte2_graficas")
TAMANOS_TIEMPO = (20, 40, 80, 120, 160, 320)
REPETICIONES = 7
COLORES = {
    "ralo": "#2F6DB2",
    "medio": "#3A7D44",
    "denso": "#D97706",
    "aleatoria": "#2F6DB2",
    "peor": "#C0392B",
    "referencia": "#777777",
}
NOMBRES_FAMILIA = {"ralo": "Rala", "medio": "Media", "denso": "Densa"}


def _fmt_decimal(valor: float, cifras: int = 6) -> str:
    return ("%." + str(cifras) + "f") % valor


def _fmt_entero(valor: int) -> str:
    return "{:,}".format(valor).replace(",", ".")


def _mediana(valores: Sequence[float]) -> float:
    return statistics.median(valores) if valores else 0.0


# ---------------------------------------------------------------- instancias

def datos_9000(cantidad: int, semilla: int) -> Tuple[List[dict], Dict[str, dict]]:
    """Corre `cantidad` instancias por familia y devuelve filas y resumen."""
    filas: List[dict] = []
    resumen: Dict[str, dict] = {}
    (n_min, n_max), (r_min, r_max) = TAMANOS["pequenos"]

    for familia, p in FAMILIAS.items():
        rng = random.Random(semilla)
        razones: List[float] = []
        no_optimas = 0
        superan = 0
        d_maximo = 0
        h_maxima = 0.0
        for i in range(cantidad):
            n = rng.randint(n_min, n_max)
            r = rng.randint(r_min, r_max)
            rr, S = instancia_aleatoria(rng, n, r, p)
            optimo = len(fuerza_bruta(rr, S))
            J, traza = voraz(rr, S)
            d = max((len(s) for s in S), default=0)
            h = cota_aproximacion(S)
            razon = len(J) / optimo
            razones.append(razon)
            no_optimas += razon > 1.0
            superan += razon > h + 1e-9
            d_maximo = max(d_maximo, d)
            h_maxima = max(h_maxima, h)
            filas.append({
                "familia": familia,
                "n": n,
                "r": r,
                "d": d,
                "optimo": optimo,
                "voraz": len(J),
                "razon": razon,
                "H_d": h,
                "trabajo": n * r * min(n, r),
                "pasos": len(traza),
            })
            if (i + 1) % 500 == 0:
                print("  %s: %d/%d" % (familia, i + 1, cantidad), file=sys.stderr, flush=True)

        resumen[familia] = {
            "instancias": cantidad,
            "optimas": cantidad - no_optimas,
            "no_optimas": no_optimas,
            "razon_media": sum(razones) / len(razones),
            "razon_maxima": max(razones),
            "superan_H_d": superan,
            "d_maximo": d_maximo,
            "H_d_maxima": h_maxima,
        }

    total = {
        "instancias": sum(x["instancias"] for x in resumen.values()),
        "optimas": sum(x["optimas"] for x in resumen.values()),
        "no_optimas": sum(x["no_optimas"] for x in resumen.values()),
        "razon_media": sum(x["razon_media"] * x["instancias"] for x in resumen.values()) / len(filas),
        "razon_maxima": max(x["razon_maxima"] for x in resumen.values()),
        "superan_H_d": sum(x["superan_H_d"] for x in resumen.values()),
        "d_maximo": max(x["d_maximo"] for x in resumen.values()),
        "H_d_maxima": max(x["H_d_maxima"] for x in resumen.values()),
    }
    resumen["total"] = total
    return filas, resumen


# ------------------------------------------------------------------- tiempos

def peor_caso_tiempos(n: int) -> Tuple[int, List[set]]:
    """Instancia con n interacciones, r = 2n - 1 categorias y n pasos del voraz.

    Cada S_j tiene las n - 1 categorias comunes y una categoria nueva distinta.
    El voraz gasta n pasos y cada paso revisa n conjuntos de tamano n.
    """
    r = 2 * n - 1
    comunes = set(range(1, n))
    S = [comunes | {n + j} for j in range(n)]
    return r, S


def medir_tiempos(semilla: int, repeticiones: int = REPETICIONES) -> List[dict]:
    """Tiempo del voraz en la familia aleatoria y en la de peor caso."""
    rng = random.Random(semilla)
    filas: List[dict] = []
    for n in TAMANOS_TIEMPO:
        rr, S = instancia_aleatoria(rng, n, n, 0.05)
        gc.collect()
        tiempos: List[float] = []
        pasos = 0
        for _ in range(repeticiones):
            t0 = time.perf_counter()
            _, traza = voraz(rr, S)
            tiempos.append(time.perf_counter() - t0)
            pasos = len(traza)
        trabajo = n * n * min(n, n)
        filas.append({
            "familia": "aleatoria",
            "n": n,
            "r": n,
            "pasos": pasos,
            "trabajo": trabajo,
            "tiempo_s": statistics.median(tiempos),
            "tiempo_por_trabajo": statistics.median(tiempos) / trabajo,
        })

        r, S = peor_caso_tiempos(n)
        gc.collect()
        tiempos = []
        pasos = 0
        for _ in range(repeticiones):
            t0 = time.perf_counter()
            _, traza = voraz(r, S)
            tiempos.append(time.perf_counter() - t0)
            pasos = len(traza)
        if pasos != n:
            raise AssertionError("el peor caso deberia usar %d pasos y uso %d" % (n, pasos))
        trabajo = n * r * min(n, r)
        filas.append({
            "familia": "peor",
            "n": n,
            "r": r,
            "pasos": pasos,
            "trabajo": trabajo,
            "tiempo_s": statistics.median(tiempos),
            "tiempo_por_trabajo": statistics.median(tiempos) / trabajo,
        })
        print("  tiempo n = %d (r = %d): aleatorio %.6f s, peor %.6f s"
              % (n, r, filas[-2]["tiempo_s"], filas[-1]["tiempo_s"]), file=sys.stderr, flush=True)
    return filas


# --------------------------------------------------------------------- SVG

def _esc(texto: str) -> str:
    return (texto.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def _svg_inicio(titulo: str, subtitulo: str) -> List[str]:
    return [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1120" '
        'viewBox="0 0 900 560">',
        '<rect width="900" height="560" fill="#ffffff"/>',
        '<text x="450" y="30" text-anchor="middle" font-family="DejaVu Sans, sans-serif" '
        'font-size="20" font-weight="bold" fill="#1f2937">%s</text>' % _esc(titulo),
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
    return "10^%d" % exponente


def _ajuste_potencial(filas: Sequence[dict]) -> Tuple[float, float]:
    """Ajuste log10(t) = a + b log10(trabajo). Devuelve (a, b)."""
    xs = [math.log10(f["trabajo"]) for f in filas]
    ys = [math.log10(max(f["tiempo_s"] * 1000.0, 1e-9)) for f in filas]
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    b = num / den if den else 1.0
    a = my - b * mx
    return a, b


def figura_tiempo(filas: Sequence[dict], destino: Path) -> None:
    """SVG de tiempo contra n*r*min(n, r), con aleatorio y peor caso."""
    left, right, top, bottom = 95, 30, 82, 82
    p0x, p1x = left, 900 - right
    p0y, p1y = 560 - bottom, top
    trabajos = [f["trabajo"] for f in filas]
    tiempos = [max(f["tiempo_s"] * 1000.0, 1e-6) for f in filas]
    xmin, xmax = min(trabajos) * 0.75, max(trabajos) * 2.0
    ymin, ymax = min(tiempos) * 0.55, max(tiempos) * 1.8
    partes = _svg_inicio(
        "Tiempo del voraz frente a n · r · min(n, r)",
        "Mediana de %d corridas; ejes logarítmicos; n = r en el caso aleatorio y r = 2n − 1 en el peor caso"
        % REPETICIONES,
    )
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
    partes.append(_texto((p0x + p1x) / 2, 548, "Trabajo teórico n · r · min(n, r)", 13, "middle"))
    partes.append(_texto(24, (p0y + p1y) / 2, "Tiempo (ms)", 13, "middle", rotar=True))

    for familia, nombre in (("aleatoria", "Aleatorio (n = r)"), ("peor", "Peor caso (r = 2n − 1)")):
        puntos = [f for f in filas if f["familia"] == familia]
        coords = [(_escala_log(f["trabajo"], xmin, xmax, p0x, p1x),
                   _escala_log(max(f["tiempo_s"] * 1000.0, 1e-6), ymin, ymax, p0y, p1y)) for f in puntos]
        color = COLORES[familia]
        for (x1, y1), (x2, y2) in zip(coords, coords[1:]):
            partes.append(_linea(x1, y1, x2, y2, color, 2.0))
        for x, y in coords:
            partes.append('<circle cx="%.2f" cy="%.2f" r="4.2" fill="%s" stroke="#ffffff" '
                          'stroke-width="1.2"/>' % (x, y, color))
        partes.append(_linea(p0x + 14, top + 18 + 22 * (0 if familia == "aleatoria" else 1),
                             p0x + 42, top + 18 + 22 * (0 if familia == "aleatoria" else 1),
                             color, 2.4))
        partes.append(_texto(p0x + 48, top + 22 + 22 * (0 if familia == "aleatoria" else 1),
                             nombre, 12))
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
                         "Ajuste potencial: pendiente %s (≤ 1)" % (("%.2f" % b).replace(".", ",")),
                         11, "end", "#555555"))
    partes += _svg_fin()
    destino.write_text("\n".join(partes) + "\n", encoding="utf-8")


def figura_razon(filas: Sequence[dict], resumen: Dict[str, dict], destino: Path) -> None:
    """SVG de razón |J|/óptimo contra H(d) para las 9000 instancias."""
    left, right, top, bottom = 80, 30, 82, 82
    p0x, p1x = left, 900 - right
    p0y, p1y = 560 - bottom, top
    h_max = max(f["H_d"] for f in filas)
    razon_max = max(f["razon"] for f in filas)
    xmin, xmax = 1.0, max(h_max, razon_max) + 0.35
    ymin, ymax = 1.0, max(h_max, razon_max) + 0.35
    partes = _svg_inicio(
        "Razón voraz/óptimo frente a H(d) en 9000 instancias",
        "Cada punto es una instancia (n ≤ 12, r ≤ 14, semilla 2026); la línea roja es la cota H(d)",
    )
    partes.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#fbfbfb" stroke="#cccccc"/>'
                  % (left, top, p1x - p0x, p0y - top))

    for k in range(0, 8):
        tick = 1.0 + 0.5 * k
        if tick > xmax + 1e-9:
            break
        x = _escala_lineal(tick, xmin, xmax, p0x, p1x)
        partes.append(_linea(x, p0y, x, p1y, "#e5e7eb", 1.0))
        partes.append(_texto(x, p0y + 18, ("%.1f" % tick).replace(".", ","), 11, "middle", "#555555"))
    for k in range(0, 8):
        tick = 1.0 + 0.5 * k
        if tick > ymax + 1e-9:
            break
        y = _escala_lineal(tick, ymin, ymax, p0y, p1y)
        partes.append(_linea(p0x, y, p1x, y, "#e5e7eb", 1.0))
        partes.append(_texto(p0x - 10, y + 4, ("%.1f" % tick).replace(".", ","), 11, "end", "#555555"))

    partes.append(_linea(p0x, p0y, p1x, p0y, "#888888", 1.2))
    partes.append(_linea(p0x, p0y, p0x, p1y, "#888888", 1.2))
    partes.append(_texto((p0x + p1x) / 2, 548, "H(d) = 1 + 1/2 + … + 1/d", 13, "middle"))
    partes.append(_texto(24, (p0y + p1y) / 2, "Razón |J| / óptimo", 13, "middle", rotar=True))

    x1 = _escala_lineal(xmin, xmin, xmax, p0x, p1x)
    y1 = _escala_lineal(xmin, ymin, ymax, p0y, p1y)
    x2 = _escala_lineal(xmax, xmin, xmax, p0x, p1x)
    y2 = _escala_lineal(xmax, ymin, ymax, p0y, p1y)
    partes.append(_linea(x1, y1, x2, y2, "#C0392B", 2.2, "7 5"))
    partes.append(_texto(p1x - 8, p1y + 48, "cota H(d)", 12, "end", "#C0392B", True))

    rng = random.Random(2026)
    for familia in FAMILIAS:
        color = COLORES[familia]
        for f in filas:
            if f["familia"] != familia:
                continue
            jitter = (rng.random() - 0.5) * 0.07
            x = _escala_lineal(f["H_d"] + jitter, xmin, xmax, p0x, p1x)
            y = _escala_lineal(f["razon"], ymin, ymax, p0y, p1y)
            partes.append('<circle cx="%.2f" cy="%.2f" r="2.0" fill="%s" fill-opacity="0.35"/>'
                          % (x, y, color))
        partes.append('<circle cx="%d" cy="%d" r="4.0" fill="%s"/>' % (p0x + 16, top + 18 + 22 * list(FAMILIAS).index(familia), color))
        partes.append(_texto(p0x + 28, top + 22 + 22 * list(FAMILIAS).index(familia),
                             "Familia %s" % NOMBRES_FAMILIA[familia], 12))

    total = resumen["total"]
    partes.append(_texto((p0x + p1x) / 2, top + 22,
                         "%d de %d superan H(d)" % (total["superan_H_d"], total["instancias"]),
                         12, "middle", "#1f2937", True))
    partes += _svg_fin()
    destino.write_text("\n".join(partes) + "\n", encoding="utf-8")


# --------------------------------------------------------------- evidencia

def escribir_csv(filas: Sequence[dict], destino: Path, campos: Sequence[str]) -> None:
    with destino.open("w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=campos)
        escritor.writeheader()
        for fila in filas:
            escritor.writerow({k: fila[k] for k in campos})


def escribir_vista_previa(resumen: Dict[str, dict], tiempos: Sequence[dict], destino: Path) -> None:
    filas = []
    for familia in list(FAMILIAS) + ["total"]:
        x = resumen[familia]
        filas.append(
            "<tr><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%.4f</td><td>%.4f</td><td>%d</td></tr>"
            % (NOMBRES_FAMILIA.get(familia, familia.capitalize()), x["instancias"], x["optimas"], x["no_optimas"],
               x["razon_media"], x["razon_maxima"], x["superan_H_d"])
        )
    filas_t = []
    for f in tiempos:
        filas_t.append(
            "<tr><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%s</td><td>%.6f</td><td>%.3e</td></tr>"
            % (f["familia"], f["n"], f["r"], f["pasos"], _fmt_entero(f["trabajo"]),
               f["tiempo_s"], f["tiempo_por_trabajo"])
        )
    html = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>Parte 2: gráficas</title>
<style>
body{font-family:system-ui,sans-serif;margin:24px;color:#1f2937;background:#fff}
h1{font-size:22px} h2{font-size:17px;margin-top:28px}
table{border-collapse:collapse;margin:10px 0 18px;font-size:13px}
th,td{border:1px solid #d1d5db;padding:5px 8px;text-align:right}
th{background:#f3f4f6} td:first-child,th:first-child{text-align:left}
img{max-width:100%;border:1px solid #e5e7eb;margin:8px 0 18px}
.nota{color:#555;font-size:13px}
</style></head><body>
<h1>Parte 2 — datos y figuras</h1>
<p class="nota">Generado por <code>src/auditoria/experimento_graficas.py</code> con semilla 2026. Los tiempos dependen de la máquina.</p>
<h2>Razón voraz/óptimo en 9000 instancias</h2>
<table><tr><th>Familia</th><th>Instancias</th><th>Óptimas</th><th>No óptimas</th><th>Razón media</th><th>Razón máxima</th><th>Superan H(d)</th></tr>
__FILAS__</table>
<img src="figura_razon.svg" alt="Razón voraz/óptimo frente a H(d)">
<h2>Tiempo del voraz</h2>
<table><tr><th>Familia</th><th>n</th><th>r</th><th>Pasos</th><th>Trabajo</th><th>Tiempo (s)</th><th>Tiempo/trabajo</th></tr>
__TIEMPOS__</table>
<img src="figura_tiempo.svg" alt="Tiempo del voraz frente al trabajo teórico">
</body></html>
"""
    html = html.replace("__FILAS__", "\n".join(filas)).replace("__TIEMPOS__", "\n".join(filas_t))
    destino.write_text(html, encoding="utf-8")


# ----------------------------------------------------------------------- CLI

def razon_por_d(filas: Sequence[dict]) -> List[dict]:
    """Razón voraz/óptimo agrupada por d (máximo |S_j|): instancias, media, máxima y H(d) de cada grupo."""
    grupos: Dict[int, List[dict]] = {}
    for f in filas:
        grupos.setdefault(f["d"], []).append(f)
    salida = []
    for d in sorted(grupos):
        g = grupos[d]
        razones = [f["razon"] for f in g]
        salida.append({"d": d, "H_d": g[0]["H_d"], "instancias": len(g),
                       "optimas": sum(abs(x - 1) < 1e-9 for x in razones),
                       "razon_media": sum(razones) / len(razones), "razon_maxima": max(razones),
                       "superan_H_d": sum(x > f["H_d"] + 1e-9 for x, f in zip(razones, g))})
    return salida


def exportar_mediciones(carpeta: Path, semilla: int, instancias: int, tiempos: Sequence[dict],
                        filas: Sequence[dict], resumen: Dict[str, dict]) -> None:
    """JSON comunes en resultados/mediciones/: tiempo contra n·r·min(n, r) y razón contra H(d)."""
    guardar_experimento(
        carpeta, "parte2_tiempo.json", algoritmo="voraz (Parte 2)",
        formula_teorica="n·r·min(n, r)", semilla=semilla, repeticiones=REPETICIONES, eje_x="trabajo",
        descripcion="Familia aleatoria (n = r, p = 0,05) y de peor caso (r = 2n − 1, n pasos)",
        puntos=[punto(f["n"], f["tiempo_s"], f["trabajo"], familia=f["familia"], n=f["n"], r=f["r"],
                      pasos=f["pasos"], trabajo=f["trabajo"]) for f in tiempos])
    if filas:
        guardar(carpeta, "parte2_razon.json", {
            "algoritmo": "voraz (Parte 2)", "semilla": semilla, "instancias_por_familia": instancias,
            "cota": "H(d) = 1 + 1/2 + … + 1/d (Johnson, 1974; Chvátal, 1979)",
            "resumen": resumen, "por_d": razon_por_d(filas)})


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Datos y figuras de la Parte 2 (voraz, H(d) y tiempo).")
    ap.add_argument("--instancias", type=int, default=3000, help="instancias por familia (por defecto 3000)")
    ap.add_argument("--semilla", type=int, default=2026)
    ap.add_argument("--salida", type=Path, default=SALIDA)
    ap.add_argument("--sin-9000", action="store_true", help="no correr las 9000 instancias; solo tiempos y figuras")
    ap.add_argument("--mediciones", type=Path, default=MEDICIONES,
                    help="carpeta de los JSON de mediciones (por defecto resultados/mediciones/)")
    args = ap.parse_args(argv)

    salida = args.salida
    salida.mkdir(parents=True, exist_ok=True)

    print("== Tiempos del voraz ==", file=sys.stderr)
    tiempos = medir_tiempos(args.semilla)
    escribir_csv(tiempos, salida / "tiempos.csv",
                 ("familia", "n", "r", "pasos", "trabajo", "tiempo_s", "tiempo_por_trabajo"))
    figura_tiempo(tiempos, salida / "figura_tiempo.svg")

    if args.sin_9000:
        resumen = {"total": {"superan_H_d": 0, "instancias": 0}}
        filas = []
    else:
        print("== 9000 instancias ==", file=sys.stderr)
        filas, resumen = datos_9000(args.instancias, args.semilla)
        escribir_csv(filas, salida / "datos_9000.csv",
                     ("familia", "n", "r", "d", "optimo", "voraz", "razon", "H_d", "trabajo", "pasos"))
        figura_razon(filas, resumen, salida / "figura_razon.svg")

    with (salida / "resumen.json").open("w", encoding="utf-8") as f:
        json.dump({
            "semilla": args.semilla,
            "instancias_por_familia": args.instancias,
            "resumen": resumen,
            "tiempos": tiempos,
        }, f, ensure_ascii=False, indent=2)

    escribir_vista_previa(resumen, tiempos, salida / "vista_previa.html")
    exportar_mediciones(args.mediciones, args.semilla, args.instancias, tiempos, filas, resumen)
    print("Listo: %s" % salida, file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
