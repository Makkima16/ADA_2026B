"""Módulo de mediciones: medir con la mediana y guardar un JSON por experimento.  [Integrante 3]

Lo usan todos los experimentos de gráficas (Parte 1, Parte 2, Variantes 1, 2 y 3) y `run_all.py`.

Qué ofrece:

* `medir(funcion, repeticiones)`: corre `funcion()` varias veces y devuelve la MEDIANA del tiempo en
  segundos (con `time.perf_counter()` y el recolector de basura apagado mientras se cronometra).
  La mediana, y no el promedio, porque una corrida interrumpida por el sistema no la mueve.
* `punto(tamano, tiempo_s, valor_teorico, **detalles)`: un punto de medición con su cociente
  tiempo / valor teórico (si la teoría se cumple, el cociente se mantiene casi constante).
* `guardar_experimento(...)`: escribe el JSON de un experimento con el formato común
  (algoritmo, fórmula teórica, semilla, repeticiones, puntos con tamaño, tiempo, valor teórico
  y cociente, y la versión del código) y lo registra en `indice.json`.
* `guardar(carpeta, archivo, contenido)`: la forma libre (la usan los experimentos que guardan
  filas que no son de tiempo, como la pérdida de la Variante 2 o la brecha de la Variante 3).
  También agrega la versión y actualiza el índice.
* `vaciar(carpeta)`: borra los JSON de la carpeta para que `run_all.py` la reescriba completa.

La semilla la fija cada experimento (por defecto `SEMILLA`); aquí no se genera nada al azar.
Este archivo no contiene ningún algoritmo del proyecto: solo cronometra y escribe archivos.
"""

import gc
import json
import statistics
import subprocess
import time
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional

RAIZ = Path(__file__).resolve().parents[1]
CARPETA = RAIZ / "resultados" / "mediciones"     # carpeta por defecto de las mediciones
SEMILLA = 2026                                   # semilla por defecto de todos los experimentos
REPETICIONES = 7                                 # corridas por punto; se reporta la mediana
INDICE = "indice.json"
CAMPOS_PUNTO = ("tamano", "tiempo_s", "valor_teorico")


def version_codigo() -> str:
    """Hash corto del commit; agrega "+cambios" si hay cambios sin commit en src/. "sin git" si no hay repositorio."""
    try:
        h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RAIZ, capture_output=True, text=True)
        if h.returncode != 0:
            return "sin git"
        sucio = subprocess.run(["git", "status", "--porcelain", "--", "src"], cwd=RAIZ,
                               capture_output=True, text=True).stdout.strip()
    except FileNotFoundError:
        return "sin git"
    return h.stdout.strip() + ("+cambios" if sucio else "")


def medir(funcion: Callable[[], object], repeticiones: int = REPETICIONES) -> float:
    """Mediana, en segundos, de `repeticiones` corridas de `funcion()` (sin argumentos).

    Antes de medir se hace una recolección de basura y durante cada corrida se apaga el
    recolector, para que una pausa suya no caiga dentro de una sola medición.
    """
    if repeticiones < 1:
        raise ValueError("hace falta al menos una repetición (llegó %r)" % (repeticiones,))
    tiempos: List[float] = []
    gc.collect()
    estaba = gc.isenabled()
    try:
        for _ in range(repeticiones):
            gc.disable()
            inicio = time.perf_counter()
            funcion()
            tiempos.append(time.perf_counter() - inicio)
            if estaba:
                gc.enable()
    finally:
        if estaba:
            gc.enable()
    return statistics.median(tiempos)


def punto(tamano, tiempo_s: float, valor_teorico: float, **detalles) -> Dict:
    """Un punto de medición: tamaño (eje x), tiempo (mediana, s), valor teórico T(n) y su cociente.

    `detalles` guarda lo que haga falta para entender el punto (n, r, m, B, pasos...).
    """
    if valor_teorico is None or valor_teorico <= 0:
        raise ValueError("el valor teórico debe ser positivo (llegó %r)" % (valor_teorico,))
    return dict(detalles, tamano=tamano, tiempo_s=tiempo_s, valor_teorico=valor_teorico,
                cociente=tiempo_s / valor_teorico)


def _actualizar_indice(carpeta: Path, nombre_archivo: Optional[str] = None) -> None:
    """Rehace `indice.json` con los experimentos presentes en la carpeta."""
    ruta_indice = carpeta / INDICE
    try:
        previos = json.loads(ruta_indice.read_text(encoding="utf-8")).get("experimentos", [])
    except (OSError, ValueError, AttributeError):
        previos = []
    nombres = set(previos) | ({nombre_archivo} if nombre_archivo else set())
    nombres = sorted(n for n in nombres if (carpeta / n).exists() and n != INDICE)
    ruta_indice.write_text(json.dumps({"experimentos": nombres}, ensure_ascii=False, indent=2), encoding="utf-8")


def guardar(carpeta: Path, nombre_archivo: str, contenido: dict) -> Path:
    """Escribe `contenido` (más la versión) en `carpeta/nombre_archivo` y registra el archivo en el índice."""
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    datos = dict(contenido, version=version_codigo())
    destino = carpeta / nombre_archivo
    destino.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    _actualizar_indice(carpeta, nombre_archivo)
    return destino


def guardar_experimento(carpeta: Path, nombre_archivo: str, *, algoritmo: str, formula_teorica: str,
                        semilla: int, repeticiones: int, puntos: Iterable[Dict], eje_x: str = "tamano",
                        **extra) -> Path:
    """JSON de un experimento de tiempo con el formato común de todo el proyecto.

    Cada punto debe traer `tamano`, `tiempo_s` y `valor_teorico` (lo arma `punto`). `extra`
    agrega campos libres (familia, parámetros fijos, descripción...).
    """
    lista = [dict(p) for p in puntos]
    if not lista:
        raise ValueError("%s: el experimento no tiene puntos" % nombre_archivo)
    for k, p in enumerate(lista, start=1):
        faltan = [c for c in CAMPOS_PUNTO if c not in p]
        if faltan:
            raise ValueError("%s: al punto %d le falta %s" % (nombre_archivo, k, ", ".join(faltan)))
        p.setdefault("cociente", p["tiempo_s"] / p["valor_teorico"])
    contenido = dict(extra, algoritmo=algoritmo, formula_teorica=formula_teorica, semilla=semilla,
                     repeticiones=repeticiones, estadistico="mediana", eje_x=eje_x, puntos=lista)
    return guardar(carpeta, nombre_archivo, contenido)


def vaciar(carpeta: Path) -> int:
    """Borra los .json de `carpeta` (y nada más) para reescribirla completa. Devuelve cuántos borró."""
    carpeta = Path(carpeta)
    if not carpeta.is_dir():
        return 0
    borrados = 0
    for p in carpeta.iterdir():
        if p.is_file() and p.suffix.lower() == ".json":
            p.unlink()
            borrados += 1
    return borrados


def experimentos(carpeta: Path = CARPETA) -> List[str]:
    """Nombres de los experimentos registrados en el índice (vacío si no hay índice)."""
    try:
        return list(json.loads((Path(carpeta) / INDICE).read_text(encoding="utf-8")).get("experimentos", []))
    except (OSError, ValueError, AttributeError):
        return []
