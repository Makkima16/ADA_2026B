"""Archivos para entregar de una ejecución: los resultados y el log de cada parte, y un zip con todo.

No calcula nada: arma los textos a partir de lo que `run_all.py` ya escribió (las filas del resumen y las trazas).

* `resultados_<parte>_<fecha>.txt`: la respuesta final de cada caso y su tiempo.
* `log_<parte>_<fecha>.txt`: la ejecución en orden: versión, comando, archivo leído y, por caso, cada
  resultado con su traza completa (las decisiones tomadas), los casos que no aplican y los errores.
* `resultados_y_logs_<fecha>.zip`: solo si se ejecutó más de una parte; trae las carpetas `resultados/` y `logs/`.
"""

import re
import zipfile
from pathlib import Path

PARTES = (
    ("parte1", "Parte 1: aceleración de la cadena"),
    ("parte2", "Parte 2: cobertura mínima de auditoría"),
    ("variante1", "Variante 1: auditoría ponderada por costo"),
    ("variante2", "Variante 2: presupuesto conjunto"),
    ("variante3", "Variante 3: etapas en paralelo"),
    ("variante4", "Variante 4: ramas que se cruzan"),
)
# Filas del resumen que son la solución de la entrega; las demás son los enfoques de comparación.
PRINCIPALES = {"parte1": "solución", "parte2": "solución", "variante1": "solo completas",
               "variante1_parcial": "con parciales", "variante2": "solo completas",
               "variante2_parcial": "con parciales", "variante3": "solución", "variante4": "solución"}
FECHA = r"\d{4}-\d{2}-\d{2}_\d{6}"
GENERADO = re.compile(r"^(?:(?:resultados|log)_(?:parte[12]|variante[1-4])_%s\.txt|resultados_y_logs_%s\.zip)$"
                      % (FECHA, FECHA))


def es_archivo_de_registro(nombre):
    """True si el nombre es de un archivo que genera este módulo (para borrarlo al regenerar)."""
    return GENERADO.match(nombre) is not None


def _grupo(fila_parte):
    for clave, _ in PARTES:
        if fila_parte == clave or fila_parte.startswith(clave + "_"):
            return clave
    return None


def _segundos(texto):
    return "%s s" % texto if texto else "sin medición"


def _texto_resultados(titulo, filas, encabezado):
    lineas = ["RESULTADOS - %s" % titulo] + encabezado + ["=" * 78]
    caso_actual = None
    for caso, parte, resultado, tiempo, _ in filas:
        if parte not in PRINCIPALES:
            continue
        if caso != caso_actual:
            lineas += ["", "Caso: %s" % caso]
            caso_actual = caso
        lineas += ["  Versión: %s" % PRINCIPALES[parte], "  Resultado: %s" % resultado,
                   "  Tiempo: %s" % _segundos(tiempo)]
    return "\n".join(lineas) + "\n"


def _texto_log(titulo, filas, encabezado, salida):
    lineas = ["LOG DE EJECUCIÓN - %s" % titulo] + encabezado + ["=" * 78]
    por_caso = {}
    for fila in filas:
        por_caso.setdefault(fila[0], []).append(fila)
    for numero, (caso, propias) in enumerate(por_caso.items(), 1):
        lineas += ["", "[%d/%d] Caso: %s" % (numero, len(por_caso), caso)]
        escritas = set()
        for _, parte, resultado, tiempo, traza in propias:
            lineas.append("  - %s: %s (%s)" % (parte, resultado, _segundos(tiempo)))
        for fila in propias:
            traza = fila[4]
            if traza and traza not in escritas and (salida / traza).is_file():
                escritas.add(traza)
                lineas += ["", "--- Detalle del paso a paso (%s) ---" % traza,
                           (salida / traza).read_text(encoding="utf-8").rstrip()]
    errores = sum(1 for f in filas if f[2].startswith("ERROR"))
    lineas += ["", "=" * 78, "Fin de la ejecución: %d caso(s), %d error(es)." % (len(por_caso), errores)]
    return "\n".join(lineas) + "\n"


def escribir_registros(salida, filas, encabezado, sello):
    """Escribe en `salida` los archivos de la ejecución y devuelve sus rutas.

    `filas` son las del resumen (caso, parte, resultado, tiempo, traza), `encabezado` una lista de líneas
    (versión, comando, etc.) y `sello` la fecha y hora que lleva el nombre (AAAA-MM-DD_HHMMSS).
    """
    salida = Path(salida)
    rutas, para_zip = [], []
    for clave, titulo in PARTES:
        propias = [f for f in filas if _grupo(f[1]) == clave]
        if not propias:
            continue
        res = salida / ("resultados_%s_%s.txt" % (clave, sello))
        log = salida / ("log_%s_%s.txt" % (clave, sello))
        res.write_text(_texto_resultados(titulo, propias, encabezado), encoding="utf-8")
        log.write_text(_texto_log(titulo, propias, encabezado, salida), encoding="utf-8")
        rutas += [res, log]
        para_zip += [(res, "resultados/" + res.name), (log, "logs/" + log.name)]
    if len(rutas) > 2:
        comprimido = salida / ("resultados_y_logs_%s.zip" % sello)
        with zipfile.ZipFile(comprimido, "w", zipfile.ZIP_DEFLATED) as z:
            for ruta, dentro in para_zip:
                z.write(ruta, dentro)
        rutas.append(comprimido)
    return rutas
