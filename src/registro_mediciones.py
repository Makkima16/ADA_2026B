"""Escritura común de los JSON de mediciones (`resultados/mediciones/`).

Cada experimento guarda su archivo con `guardar`, que le agrega la versión del código y
actualiza `indice.json` sin borrar los experimentos escritos por otros scripts.
"""

import json
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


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


def guardar(carpeta: Path, nombre_archivo: str, contenido: dict) -> None:
    """Escribe `contenido` (más la versión) en `carpeta/nombre_archivo` y registra el archivo en el índice."""
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    datos = dict(contenido, version=version_codigo())
    (carpeta / nombre_archivo).write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    ruta_indice = carpeta / "indice.json"
    try:
        previos = json.loads(ruta_indice.read_text(encoding="utf-8")).get("experimentos", [])
    except (OSError, ValueError, AttributeError):
        previos = []
    nombres = sorted(n for n in set(previos) | {nombre_archivo} if (carpeta / n).exists())
    ruta_indice.write_text(json.dumps({"experimentos": nombres}, ensure_ascii=False, indent=2), encoding="utf-8")
