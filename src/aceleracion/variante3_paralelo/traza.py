"""Texto de evidencia de un caso de la Variante 3 (resultado, tiempo y traza)."""

from .exacto import N_MAX_EXACTO
from .resolver import ResultadoCaso


def _nombres(resultado, etapas, separador=", "):
    if not etapas:
        return "(ninguna)"
    return separador.join(resultado.instancia.etiqueta_etapa(i) for i in etapas)


def _bloque_solucion(resultado, titulo, s):
    return [
        titulo,
        "  Etapas aceleradas: %s" % _nombres(resultado, s.aceleradas),
        "  Costo: %d de %d" % (s.costo, resultado.B),
        "  Duración final: %d (ahorro %d)" % (s.duracion, s.ahorro),
        "  Ruta crítica final: %s" % _nombres(resultado, s.ruta_critica, " -> "),
        "  Comprobación de la solución: %s" % ("correcta" if s.valida else "FALLÓ"),
        "  Tiempo: %.6f s" % s.tiempo_s,
    ]


def formatear_resultado(resultado: ResultadoCaso, titulo: str = "Variante 3: etapas en paralelo") -> str:
    inst = resultado.instancia
    lineas = [
        "Caso: %s" % resultado.nombre,
        "%s (n = %d, m = %d, B = %d)"
        % (titulo, resultado.n, resultado.m, resultado.B),
        "Duración sin acelerar: %d" % resultado.duracion_original,
        "Ruta crítica sin acelerar: %s" % _nombres(resultado, resultado.ruta_original, " -> "),
        "",
    ]

    if resultado.exacto is None:
        lineas.append("Exacto: no se corre (n = %d supera el límite %d)" % (resultado.n, N_MAX_EXACTO))
    else:
        lineas += _bloque_solucion(resultado, "Exacto (enumeración de subconjuntos)", resultado.exacto)
    lineas.append("")
    lineas += _bloque_solucion(resultado, "Heurística (mejor d/c en la ruta crítica; sin garantía)",
                               resultado.heuristica)

    if resultado.exacto is not None:
        brecha = resultado.heuristica.duracion - resultado.exacto.duracion
        lineas += ["", "Brecha de la heurística (duración menos la óptima): %d" % brecha]

    lineas += ["", "Traza de la heurística"]
    for k, p in enumerate(resultado.pasos, start=1):
        candidatas = ", ".join("%s (d=%d, c=%d)" % (inst.etiqueta_etapa(i), inst.d[i - 1], inst.c[i - 1])
                               for i in p.candidatas)
        lineas += [
            "  Paso %d" % k,
            "    Ruta crítica (duración %d): %s" % (p.duracion_antes, _nombres(resultado, p.ruta, " -> ")),
            "    Candidatas: %s" % candidatas,
            "    Se acelera %s: duración %d, presupuesto restante %d"
            % (inst.etiqueta_etapa(p.etapa), p.duracion_despues, p.restante),
        ]
    lineas.append("  Fin: ninguna etapa de la ruta crítica actual reduce algo y cabe en el presupuesto "
                  "restante (%d)." % (resultado.B - resultado.heuristica.costo))
    return "\n".join(lineas) + "\n"
