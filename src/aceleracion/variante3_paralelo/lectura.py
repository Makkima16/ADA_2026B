"""Lectura de casos de la Variante 3 (etapas en paralelo).

Usa los mismos campos de la Parte 1 (``parametros.presupuesto_aceleracion_B`` y
``etapas``) y además ``flujo``: una lista de aristas de precedencia
``{"origen": "E01", "destino": "E02"}``. Se comprueba que las aristas nombren
etapas existentes, que no se repitan y que el grafo no tenga ciclos.

Las etapas se numeran 1..n según su orden en ``etapas``; los ids solo se usan
para mostrar los nombres. Un archivo sin ``flujo`` no trae datos de esta
variante; ``"flujo": []`` es un grafo válido sin precedencias.
"""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple, Union

from aceleracion.base.lectura import ErrorDeLectura, solo_presupuesto_conjunto
from aceleracion.base.lectura import leer_instancia as leer_etapas

from .ruta import ErrorDeCiclo, orden_topologico


@dataclass
class InstanciaDAG:
    """Una instancia de la Variante 3: nombre, t, c, d (por etapa), B y aristas (u, v)."""
    nombre: str
    t: List[int]
    c: List[int]
    d: List[int]
    B: int
    aristas: List[Tuple[int, int]]
    ids_etapa: Tuple[str, ...] = ()       # opcional: "E01", "E02"... para la traza

    def etiqueta_etapa(self, i: int) -> str:
        """Nombre de la etapa i (1..n): su id si existe, si no el número."""
        return self.ids_etapa[i - 1] if self.ids_etapa else str(i)


def trae_datos(ruta: Union[str, Path]) -> bool:
    """¿El archivo trae datos de la Variante 3? Es decir, ¿es un .json con la clave `flujo`?

    Un JSON ilegible se deja pasar: `leer_instancia` informa el error de formato.
    """
    camino = Path(ruta)
    if camino.suffix.lower() != ".json":
        return False
    try:
        with open(camino, encoding="utf-8") as f:
            datos = json.load(f)
    except (OSError, ValueError):
        return True
    if not isinstance(datos, dict) or "flujo" not in datos:
        return False
    return not solo_presupuesto_conjunto(datos.get("parametros"))   # esos casos son de la Variante 2


def leer_instancia(ruta: Union[str, Path]) -> InstanciaDAG:
    """Lee un caso `.json` de la Variante 3.  T = O(n + m)."""
    base = leer_etapas(ruta)  # valida t, c, d, B e ids igual que en la Parte 1
    nombre = base.nombre
    with open(ruta, encoding="utf-8") as f:
        flujo = json.load(f).get("flujo")
    if not isinstance(flujo, list):
        raise ErrorDeLectura("%s: falta 'flujo' o no es una lista de aristas" % nombre)

    numero = {eid: i for i, eid in enumerate(base.ids_etapa, start=1)}
    aristas: List[Tuple[int, int]] = []
    vistas = set()
    for k, arista in enumerate(flujo, start=1):
        if not isinstance(arista, dict):
            raise ErrorDeLectura("%s: la arista número %d no es un objeto con 'origen' y 'destino'" % (nombre, k))
        extremos = []
        for clave in ("origen", "destino"):
            eid = arista.get(clave)
            if not isinstance(eid, str) or eid not in numero:
                raise ErrorDeLectura("%s: arista número %d: '%s' no es el id de una etapa (llegó %r)"
                                     % (nombre, k, clave, eid))
            extremos.append(numero[eid])
        par = (extremos[0], extremos[1])
        if par in vistas:
            raise ErrorDeLectura("%s: la arista %s -> %s está repetida"
                                 % (nombre, arista["origen"], arista["destino"]))
        vistas.add(par)
        aristas.append(par)

    inst = InstanciaDAG(nombre, base.t, base.c, base.d, base.B, aristas, base.ids_etapa)
    try:
        orden_topologico(len(inst.t), aristas)
    except ErrorDeCiclo as e:
        recorrido = " -> ".join(inst.etiqueta_etapa(v) for v in e.ciclo + e.ciclo[:1])
        raise ErrorDeLectura("%s: el flujo tiene un ciclo: %s" % (nombre, recorrido))
    return inst
