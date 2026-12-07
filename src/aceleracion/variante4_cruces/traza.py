"""Texto de evidencia de un caso de la Variante 4 (resultado, tiempo y traza)."""

from aceleracion.variante3_paralelo.traza import formatear_resultado
from aceleracion.variante3_paralelo.ruta import ruta_mas_larga

from .variante4 import MAX_RUTAS_LISTADAS, ResultadoVariante4, duraciones_con


def _nombres(inst, etapas, separador=", "):
    if not etapas:
        return "(ninguna)"
    return separador.join(inst.etiqueta_etapa(i) for i in etapas)


def _bloque_mochila(inst, titulo, m):
    diferencia = m.duracion_flujo - m.duracion_ruta_despues
    lineas = [
        titulo,
        "  Ruta usada (duración %d): %s" % (m.duracion_ruta_antes, _nombres(inst, m.ruta, " -> ")),
        "  Etapas aceleradas: %s" % _nombres(inst, m.aceleradas),
        "  Costo: %d de %d" % (m.costo, inst.B),
        "  Duración de esa ruta después: %d" % m.duracion_ruta_despues,
        "  Duración del flujo completo: %d" % m.duracion_flujo,
        "  Ruta crítica del flujo: %s" % _nombres(inst, m.ruta_critica_flujo, " -> "),
        "  Tiempo: %.6f s" % m.tiempo_s,
    ]
    if diferencia:
        lineas.append("  La ruta promete %d, pero el flujo dura %d (%d más): otra ruta quedó siendo la crítica."
                      % (m.duracion_ruta_despues, m.duracion_flujo, diferencia))
    else:
        lineas.append("  En este caso el flujo dura lo mismo que la ruta: ninguna otra ruta quedó más larga.")
    return lineas


def _tabla_de_rutas(inst, resultado):
    base = resultado.base
    columnas = [("Sin acelerar", []),
                ("Mochila 1 ruta", resultado.sobre_ruta_original.aceleradas),
                ("Heurística", base.heuristica.aceleradas)]
    if base.exacto is not None:
        columnas.append(("Óptimo", base.exacto.aceleradas))

    textos = [_nombres(inst, ruta, " -> ") for ruta in resultado.rutas]
    ancho = max([len(x) for x in textos] + [len("Máximo (duración del flujo)")])
    lineas = ["  %-*s" % (ancho, "Ruta") + "".join("  %14s" % nombre for nombre, _ in columnas)]
    for texto, ruta in zip(textos, resultado.rutas):
        valores = [sum(duraciones_con(inst, a)[i - 1] for i in ruta) for _, a in columnas]
        lineas.append("  %-*s" % (ancho, texto) + "".join("  %14d" % v for v in valores))
    maximos = [ruta_mas_larga(duraciones_con(inst, a), inst.aristas)[0] for _, a in columnas]
    lineas.append("  %-*s" % (ancho, "Máximo (duración del flujo)") + "".join("  %14d" % v for v in maximos))
    return lineas


def formatear_variante4(resultado: ResultadoVariante4) -> str:
    base = resultado.base
    inst = base.instancia
    lineas = [formatear_resultado(base, titulo="Variante 4: etapas en paralelo con cruces").rstrip("\n"), ""]

    lineas.append("Mochila resuelta sobre una sola ruta (como si el flujo fuera una cadena)")
    lineas.append("")
    lineas += _bloque_mochila(inst, "Sobre la ruta crítica sin acelerar", resultado.sobre_ruta_original)
    if resultado.sobre_ruta_heuristica is not None:
        lineas.append("")
        lineas += _bloque_mochila(inst, "Sobre la ruta crítica final de la heurística",
                                  resultado.sobre_ruta_heuristica)

    lineas += ["", "Rutas completas del flujo: %d" % resultado.total_rutas]
    if resultado.rutas is None:
        lineas.append("  No se listan: son más de %d." % MAX_RUTAS_LISTADAS)
    else:
        lineas += _tabla_de_rutas(inst, resultado)
    return "\n".join(lineas) + "\n"
