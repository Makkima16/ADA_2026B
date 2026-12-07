"""Visor de la sustentación individual: reglas de reparto del presupuesto conjunto (Variante 2).

Página aparte de la Variante 2. No calcula nada propio: resuelve el caso con `resolver_variante2`
(a través de `visor_conjunto.analizar`) y devuelve solo lo que corresponde a las tres reglas.
"""

from functools import lru_cache
from pathlib import Path

import visor_conjunto

RAIZ = Path(__file__).resolve().parent.parent
CASO_SUSTENTACION = RAIZ / "datos_entrega" / "data-segunda-entrega" / "g3" / "variante_2.json"


def analizar(texto, nombre):
    """Resuelve el caso y devuelve el caso, la regla activa y el plan de cada regla."""
    v = visor_conjunto.analizar(texto, nombre)
    salida = {k: v[k] for k in ("nombre", "n", "r", "B", "hay_solucion", "motivo_sin_solucion",
                                "duracion_original", "a_estrella", "costo_voraz")}
    salida["sustentacion"] = v.get("sustentacion")
    return salida


@lru_cache(maxsize=1)
def ejemplos():
    """El dato de la sustentación (50 etapas) y los ejemplos de la Variante 2."""
    lista = []
    if CASO_SUSTENTACION.is_file():
        lista.append({"nombre": CASO_SUSTENTACION.stem, "titulo": "Dato de la sustentación",
                      "descripcion": "Presupuesto conjunto con 50 etapas (datos_entrega)",
                      "texto": CASO_SUSTENTACION.read_text(encoding="utf-8")})
    return tuple(lista) + tuple(visor_conjunto.ejemplos())
