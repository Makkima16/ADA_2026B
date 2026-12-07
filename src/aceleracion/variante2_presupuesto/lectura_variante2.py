"""Lectura de casos para la Variante 2 (presupuesto conjunto de aceleración y auditoría).

Reutiliza sin cambios:
- `aceleracion.lectura.leer_instancia` (etapas t_i, c_i, d_i)
- `auditoria.lectura.leer_instancia` (categorías y cobertura)
- `auditoria.lectura_ponderada.leer_opciones` (opciones completas y parciales)

Y lee el campo `parametros.presupuesto_conjunto_aceleracion_y_auditoria`.
"""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Union

from auditoria.base import lectura as lectura_p2
from auditoria.variante1_ponderada.lectura_ponderada import OpcionesAuditoria, leer_opciones

from aceleracion.base import lectura as lectura_p1
from aceleracion.base.lectura import ErrorDeLectura, _entero
from aceleracion.base.resolver import InstanciaAceleracion

CAMPO_PRESUPUESTO_CONJUNTO = "presupuesto_conjunto_aceleracion_y_auditoria"


@dataclass(frozen=True)
class InstanciaVariante2:
    nombre: str
    instancia_p1: InstanciaAceleracion
    opciones_auditoria: OpcionesAuditoria
    B_conjunto: int


def trae_datos(ruta: Union[str, Path]) -> bool:
    """True si el archivo .json trae `parametros.presupuesto_conjunto_aceleracion_y_auditoria`."""
    camino = Path(ruta)
    if camino.suffix.lower() != ".json":
        return False
    try:
        with open(camino, encoding="utf-8") as f:
            datos = json.load(f)
    except (OSError, ValueError):
        return False
    if not isinstance(datos, dict):
        return False
    parametros = datos.get("parametros")
    return isinstance(parametros, dict) and CAMPO_PRESUPUESTO_CONJUNTO in parametros


def leer_instancia_variante2(ruta: Union[str, Path]) -> Optional[InstanciaVariante2]:
    """Lee un caso `.json` para la Variante 2. Devuelve None si no trae presupuesto conjunto."""
    camino = Path(ruta)
    nombre = camino.stem
    if camino.suffix.lower() != ".json":
        return None
    try:
        with open(camino, encoding="utf-8") as f:
            datos = json.load(f)
    except (OSError, ValueError) as e:
        raise ErrorDeLectura("%s: no se pudo leer JSON: %s" % (nombre, e))

    if not isinstance(datos, dict):
        raise ErrorDeLectura("%s: el JSON debe ser un objeto" % nombre)
    parametros = datos.get("parametros")
    if not isinstance(parametros, dict) or CAMPO_PRESUPUESTO_CONJUNTO not in parametros:
        return None

    b_conj = parametros.get(CAMPO_PRESUPUESTO_CONJUNTO)
    if not _entero(b_conj):
        raise ErrorDeLectura(
            "%s: 'parametros.%s' debe ser un entero >= 0 (recibido %r)"
            % (nombre, CAMPO_PRESUPUESTO_CONJUNTO, b_conj)
        )

    # El B de la instancia de la Parte 1 no se usa en la Variante 2; si el caso no lo trae, se pasa el conjunto.
    propio = parametros.get("presupuesto_aceleracion_B")
    inst_p1 = lectura_p1.leer_instancia(camino, presupuesto=b_conj if propio is None else None)
    inst_p2 = lectura_p2.leer_instancia(camino)
    opciones = leer_opciones(camino, inst_p2)
    if opciones is None:
        raise ErrorDeLectura(
            "%s: la Variante 2 requiere costos de auditoría ('variaciones_auditoria' o 'costo_auditoria')"
            % nombre
        )

    return InstanciaVariante2(nombre, inst_p1, opciones, b_conj)