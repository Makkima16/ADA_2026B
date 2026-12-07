"""Reconoce los casos de la Variante 4.

La lectura de los datos es la de la Variante 3 (mismas etapas y mismo `flujo`). Un caso
se declara de la Variante 4 con `parametros.variante = "paralelo_con_cruces"`.
"""

import json
from pathlib import Path
from typing import Union

ETIQUETA_VARIANTE4 = "paralelo_con_cruces"


def es_con_cruces(ruta: Union[str, Path]) -> bool:
    """¿El archivo se declara como caso con ramas que se cruzan? Un archivo ilegible devuelve False."""
    camino = Path(ruta)
    if camino.suffix.lower() != ".json":
        return False
    try:
        with open(camino, encoding="utf-8") as f:
            parametros = json.load(f)["parametros"]
        return parametros.get("variante") == ETIQUETA_VARIANTE4
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return False
