"""Prueba los casos de `pruebas/casos_temporales/` llamando a `run_all.py` (no reimplementa nada).

`run_all.py` es del integrante 3 y es el único que corre las tres partes; aquí solo se le pasa la
carpeta de casos y la de resultados temporales. Después se leen sus archivos (`resumen.csv`,
`comparacion.md` y las trazas) para mostrarlos.
"""

import csv
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple

from generacion_casos.carpetas import (CASOS_TEMPORALES, RAIZ, RESULTADOS_TEMPORALES, listar_casos, nombre_seguro,
                                       vaciar)
from registro_ejecucion import es_archivo_de_registro

TIEMPO_MAXIMO_S = 300
EJECUCIONES = RAIZ / "ejecuciones"
# Parte de una página del visor -> valor de --partes en run_all.py.
OPCION_PARTES = {"parte1": "parte1", "parte2": "parte2", "variante1": "variante", "variante2": "variante2",
                 "variante3": "variante3", "variante4": "variante4"}


def listar_registros(salida: Path) -> List[str]:
    """Nombres de los resultados, logs y zip que hay en una carpeta de salida (el zip primero)."""
    salida = Path(salida)
    if not salida.is_dir():
        return []
    return sorted((p.name for p in salida.iterdir() if es_archivo_de_registro(p.name)),
                  key=lambda n: (not n.endswith(".zip"), n))


def conservar_zip(salida: Path = RESULTADOS_TEMPORALES, destino: Path = EJECUCIONES) -> str:
    """Copia el zip de `salida` a `destino/aleatorios_<fecha>/`, que no se vacía. Devuelve la ruta de la copia.

    "" si en `salida` no hay zip. Llamarla otra vez sobre el mismo zip no crea copias nuevas.
    """
    zips = [n for n in listar_registros(salida) if n.endswith(".zip")]
    if not zips:
        return ""
    copia = Path(destino) / ("aleatorios_" + zips[0][len("resultados_y_logs_"):-len(".zip")]) / zips[0]
    if not copia.is_file():
        copia.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(Path(salida) / zips[0], copia)
    return str(copia)


def guardar_ejecucion(parte: str, texto: str, nombre: str, destino: Path = EJECUCIONES) -> Tuple[Path, List[str]]:
    """Corre `run_all.py` sobre un caso y una sola parte, en una carpeta nueva dentro de `destino`.

    El caso queda copiado en `entrada/`. Devuelve la carpeta y los nombres de los resultados y del log.
    """
    if parte not in OPCION_PARTES:
        raise ValueError("parte desconocida: %s" % parte)
    base = "%s_%s" % (parte, datetime.now().strftime("%Y-%m-%d_%H%M%S"))
    carpeta, k = Path(destino) / base, 2
    while carpeta.exists():
        carpeta, k = Path(destino) / ("%s_%d" % (base, k)), k + 1
    entrada = carpeta / "entrada"
    entrada.mkdir(parents=True)
    extension = ".json" if texto.lstrip().startswith("{") else ".txt"
    (entrada / (nombre_seguro(nombre) + extension)).write_text(texto, encoding="utf-8")
    proceso = subprocess.run([sys.executable, str(RAIZ / "run_all.py"), "--casos", str(entrada), "--salida", str(carpeta),
                              "--partes", OPCION_PARTES[parte], "--sin-tabla"], cwd=str(RAIZ), capture_output=True,
                             text=True, timeout=TIEMPO_MAXIMO_S)
    archivos = listar_registros(carpeta)
    if not archivos:
        raise ValueError("no se generaron archivos: %s" % (proceso.stderr.strip() or "el caso no sirve para esta parte"))
    return carpeta, archivos


def probar(casos: Path = CASOS_TEMPORALES, salida: Path = RESULTADOS_TEMPORALES) -> subprocess.CompletedProcess:
    """Vacía `salida` y corre `run_all.py` sobre `casos`. No lanza error si algún caso falla (queda en su evidencia)."""
    if not listar_casos(casos):
        raise ValueError("no hay casos que probar en %s; genera primero" % casos)
    vaciar(salida)
    return subprocess.run([sys.executable, str(RAIZ / "run_all.py"), "--casos", str(casos), "--salida", str(salida),
                           "--sin-tabla"], cwd=str(RAIZ), capture_output=True, text=True, timeout=TIEMPO_MAXIMO_S)


def leer_resumen(salida: Path = RESULTADOS_TEMPORALES) -> List[Dict[str, str]]:
    """Filas de `resumen.csv` (caso, parte, resultado, tiempo_s, traza). Lista vacía si aún no se probó."""
    ruta = Path(salida) / "resumen.csv"
    if not ruta.is_file():
        return []
    with open(ruta, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def leer_comparacion(salida: Path = RESULTADOS_TEMPORALES) -> str:
    ruta = Path(salida) / "comparacion.md"
    return ruta.read_text(encoding="utf-8") if ruta.is_file() else ""


def leer_traza(archivo: str, salida: Path = RESULTADOS_TEMPORALES) -> str:
    """Texto de una traza. Solo acepta nombres que aparezcan en `resumen.csv` (sin rutas)."""
    if not archivo or archivo not in {fila["traza"] for fila in leer_resumen(salida)}:      # las filas «no aplica» tienen la traza vacía
        raise FileNotFoundError(archivo)
    return (Path(salida) / archivo).read_text(encoding="utf-8")


def leer_resumen_enfoques(salida: Path = RESULTADOS_TEMPORALES) -> dict:
    """`resumen_enfoques.json` de la última prueba (los resúmenes por parte que arma run_all.py). {} si aún no se probó."""
    ruta = Path(salida) / "resumen_enfoques.json"
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.is_file() else {}
