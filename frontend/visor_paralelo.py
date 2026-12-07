"""Datos de las Variantes 3 y 4 para el visor (páginas /paralelo y /cruces).

No contiene lógica del problema: lee con `aceleracion.variante3_paralelo.lectura`, resuelve con
`resolver_caso` y toma la evidencia de `formatear_resultado`. Solo agrega lo que
hace falta para dibujar (la columna de cada etapa) y los casos de ejemplo.
"""

import json
import tempfile
from functools import lru_cache
from pathlib import Path

from aceleracion.variante3_paralelo.contraejemplo import buscar
from aceleracion.variante3_paralelo.exacto import N_MAX_EXACTO
from aceleracion.variante3_paralelo.lectura import leer_instancia
from aceleracion.variante3_paralelo.resolver import resolver_caso
from aceleracion.variante3_paralelo.ruta import orden_topologico
from aceleracion.variante3_paralelo.traza import formatear_resultado
from aceleracion.variante4_cruces.traza import formatear_variante4
from aceleracion.variante4_cruces.variante4 import duraciones_con, resolver_variante4

RAIZ = Path(__file__).resolve().parents[1]
CASO_DOCENTE = RAIZ / "casos" / "entrada_G3_mochila_20_nodos.json"
MAX_ETAPAS_VISOR = 200   # con más etapas el dibujo no se entiende y la traza crece como n^2


def _columnas(n, aristas):
    """Columna de cada etapa en el dibujo: una más que la mayor de sus predecesoras."""
    columna = [0] * (n + 1)
    sucesores = [[] for _ in range(n + 1)]
    for u, v in aristas:
        sucesores[u].append(v)
    for u in orden_topologico(n, aristas):
        for v in sucesores[u]:
            columna[v] = max(columna[v], columna[u] + 1)
    return columna[1:]


def _solucion(s):
    if s is None:
        return None
    return {"aceleradas": s.aceleradas, "duracion": s.duracion, "costo": s.costo, "ahorro": s.ahorro,
            "ruta": s.ruta_critica, "tiempo_s": s.tiempo_s, "valida": s.valida}


def _leer(texto, nombre):
    with tempfile.TemporaryDirectory(prefix="frontend_paralelo_") as directorio:
        camino = Path(directorio) / ("%s.json" % nombre)
        camino.write_text(texto, encoding="utf-8")
        inst = leer_instancia(camino)
    if len(inst.t) > MAX_ETAPAS_VISOR:
        raise ValueError("el visor admite hasta %d etapas (el caso tiene %d)" % (MAX_ETAPAS_VISOR, len(inst.t)))
    return inst


def analizar(texto, nombre):
    """Variante 3: lee y resuelve el caso. Lanza ValueError si el caso no sirve."""
    inst = _leer(texto, nombre)
    r = resolver_caso(inst)
    return _datos(inst, r, formatear_resultado(r))


def analizar_cruces(texto, nombre):
    """Variante 4: lo de la Variante 3 más la mochila sobre una sola ruta y la tabla de rutas."""
    inst = _leer(texto, nombre)
    v4 = resolver_variante4(inst)
    datos = _datos(inst, v4.base, formatear_variante4(v4))
    m = v4.sobre_ruta_original
    columnas = [("Sin acelerar", []), ("Mochila sobre una ruta", m.aceleradas), ("Método rápido", v4.base.heuristica.aceleradas)]
    if v4.base.exacto is not None:
        columnas.append(("Mejor posible", v4.base.exacto.aceleradas))
    filas = []
    for ruta in v4.rutas or []:
        filas.append({"ruta": ruta, "duraciones": [sum(duraciones_con(inst, a)[i - 1] for i in ruta) for _, a in columnas]})
    datos["mochila"] = {"ruta": m.ruta, "aceleradas": m.aceleradas, "costo": m.costo, "promete": m.duracion_ruta_despues,
                        "duracion": m.duracion_flujo, "ruta_critica": m.ruta_critica_flujo, "tiempo_s": m.tiempo_s}
    datos["rutas"] = {"total": v4.total_rutas, "columnas": [nombre for nombre, _ in columnas],
                      "filas": filas if v4.rutas is not None else None}
    return datos


def _datos(inst, r, evidencia):
    return {
        "nombre": r.nombre, "n": r.n, "m": r.m, "B": r.B,
        "ids": [inst.etiqueta_etapa(i) for i in range(1, r.n + 1)],
        "t": inst.t, "c": inst.c, "d": inst.d, "aristas": inst.aristas,
        "columnas": _columnas(r.n, inst.aristas),
        "duracion_original": r.duracion_original, "ruta_original": r.ruta_original,
        "exacto": _solucion(r.exacto), "limite_exacto": N_MAX_EXACTO,
        "heuristica": _solucion(r.heuristica),
        "pasos": [{"ruta": p.ruta, "duracion_antes": p.duracion_antes, "candidatas": p.candidatas,
                   "etapa": p.etapa, "restante": p.restante, "duracion_despues": p.duracion_despues}
                  for p in r.pasos],
        "evidencia": evidencia,
    }


def _texto_caso(inst):
    """El caso como .json en el formato de la profesora (E01, E02...)."""
    ids = ["E%02d" % i for i in range(1, len(inst.t) + 1)]
    return json.dumps({
        "parametros": {"presupuesto_aceleracion_B": inst.B},
        "flujo": [{"origen": ids[u - 1], "destino": ids[v - 1]} for u, v in inst.aristas],
        "etapas": [{"id": ids[k], "duracion_normal": inst.t[k], "costo_aceleracion": inst.c[k],
                    "reduccion_tiempo_si_acelera": inst.d[k]} for k in range(len(inst.t))],
    }, indent=2)


@lru_cache(maxsize=1)
def ejemplos():
    """Casos listos para abrir: los dos contraejemplos (búsqueda con semilla fija) y el de la profesora."""
    lista = [
        {"nombre": "ejemplo_ramas", "titulo": "Falla por las ramas",
         "descripcion": "El método rápido gasta parte del presupuesto sin ganar nada y termina peor que lo posible", "texto": _texto_caso(buscar("ramas"))},
        {"nombre": "ejemplo_razon", "titulo": "Falla al mirar solo cuánto ahorra por unidad de costo",
         "descripcion": "Dos etapas en fila: mirar solo el ahorro por unidad de costo lleva a elegir mal",
         "texto": _texto_caso(buscar("cualquiera"))},
    ]
    if CASO_DOCENTE.is_file():
        lista.append({"nombre": CASO_DOCENTE.stem, "titulo": "Caso de la profesora",
                      "descripcion": "20 etapas en cadena: coincide con la Parte 1",
                      "texto": CASO_DOCENTE.read_text(encoding="utf-8")})
    return lista


@lru_cache(maxsize=1)
def ejemplos_cruces():
    """Casos con ramas que se cruzan que ya están en el repositorio."""
    candidatos = [
        (RAIZ / "pruebas" / "casos_propios" / "variante4" / "simulado_cruces.json", "Seis etapas, dos cruces",
         "Mirar una sola ruta promete mucho menos de lo que el proceso dura de verdad"),
        (RAIZ / "data" / "data-segunda-entrega" / "g3" / "variante_4.json", "Dato de prueba de la segunda entrega",
         "Diez etapas con varios cruces"),
    ]
    return [{"nombre": ruta.stem, "titulo": titulo, "descripcion": descripcion, "texto": ruta.read_text(encoding="utf-8")}
            for ruta, titulo, descripcion in candidatos if ruta.is_file()]
