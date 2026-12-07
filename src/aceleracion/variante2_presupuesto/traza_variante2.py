"""Traza y formateo de resultados para la Variante 2 (presupuesto conjunto).  [Integrante 1]"""

from aceleracion.base.traza import B_MAX_TABLA, formatear_decisiones, formatear_tabla
from .variante2 import ResultadoVariante2


def _g(x) -> str:
    return "%g" % x


def formatear_variante2(rv2: ResultadoVariante2) -> str:
    """Devuelve la traza completa de la Variante 2 con todos los campos exigidos."""
    lineas = [
        "Caso: %s   (Variante 2 — Presupuesto conjunto: %s)" % (rv2.nombre, rv2.version_auditoria),
        "n = %d etapas | r = %d categorías | q = %d opciones de auditoría | B conjunto = %d"
        % (rv2.n, rv2.r, rv2.q, rv2.B_conjunto),
        "",
    ]

    if not rv2.hay_solucion:
        lineas.append("Estado: %s" % rv2.motivo_sin_solucion)
        if rv2.a_estrella is not None:
            lineas.append("Costo mínimo de auditoría (a*): %s" % _g(rv2.a_estrella))
        if rv2.costo_voraz_auditoria is not None:
            lineas.append("Costo del voraz ponderado: %s" % _g(rv2.costo_voraz_auditoria))
        lineas.append("Tiempo de ejecución (V2): %.6f s" % rv2.tiempo_s)
        return "\n".join(lineas)

    op = rv2.opciones_auditoria
    etq_aud = op.instancia.etiqueta_interaccion if op is not None else str
    inst_p1 = rv2.instancia_p1
    etq_p1 = inst_p1.etiqueta_etapa if inst_p1 is not None else str

    if rv2.regla is not None:
        plan = rv2.reglas[rv2.regla - 1]
        lineas += ["Regla %d de reparto del presupuesto" % rv2.regla, ""]
        lineas += ["   %s" % paso for paso in plan.pasos]
        lineas += [
            "",
            "Resultado de la variante:",
            "   Interacciones auditadas: %s" % ", ".join(etq_aud(k) for k in plan.J),
            "   Etapas aceleradas: %s" % (", ".join(etq_p1(i) for i in plan.aceleradas) or "ninguna"),
            "   Costo: auditoría %g + aceleración %d = %g de B = %d"
            % (plan.costo_auditoria, plan.costo_aceleracion,
               plan.costo_auditoria + plan.costo_aceleracion, rv2.B_conjunto),
            "   Duración final: %d (original %d)" % (plan.duracion, rv2.duracion_original),
            "",
            "Referencia exacta (a* = %g y DP con B - a*): duración %d" % (rv2.a_estrella, rv2.duracion_exacta),
            "Tiempo de a* y la DP: %.6f s" % rv2.tiempo_s,
        ]
        return "\n".join(lineas)

    aud_opt_txt = ", ".join(etq_aud(k) for k in (rv2.J_optimo or []))
    aud_voraz_txt = ", ".join(etq_aud(k) for k in (rv2.J_voraz or []))
    acel_txt = ", ".join(etq_p1(i) for i in rv2.aceleradas) if rv2.aceleradas else "ninguna"

    lineas += [
        "1. Auditoría óptima (a*):",
        "   - Costo mínimo a*: %s   (método: %s)" % (_g(rv2.a_estrella), rv2.metodo_a_estrella),
        "   - Interacciones auditadas (óptimo): %s" % aud_opt_txt,
        "   - Costo del voraz ponderado (depurado): %s   (%s)" % (_g(rv2.costo_voraz_auditoria), aud_voraz_txt),
        "   - Cota teórica H(d): %.4f   (costo máximo garantizado del voraz: H(d) * a* = %s)"
        % (rv2.cota_Hd, _g(rv2.cota_Hd * rv2.a_estrella)),
        "",
        "2. Aceleración con presupuesto restante B_dp = B - a* = %d:" % rv2.B_restante_exacto,
        "   - Etapas aceleradas: %s   (%s)" % (rv2.aceleradas, acel_txt),
        "   - Costo de aceleración usado: %d de %d" % (rv2.costo_aceleracion, rv2.B_restante_exacto),
        "   - Costo total combinado (a* + aceleración): %s de B = %d"
        % (_g(rv2.a_estrella + rv2.costo_aceleracion), rv2.B_conjunto),
        "   - Ahorro obtenido: %d" % rv2.ahorro_exacto,
        "   - Duración final: %d (original %d)" % (rv2.duracion_final, rv2.duracion_original),
        "",
        "3. Comparación exacta (a*) vs voraz en auditoría:",
    ]

    if rv2.hay_solucion_voraz:
        lineas += [
            "   - Presupuesto restante con voraz: %d (ahorro DP resultante: %d)"
            % (rv2.B_restante_voraz, rv2.ahorro_con_voraz),
            "   - Pérdida real de ahorro por usar voraz en vez de a*: %d" % rv2.perdida_real,
            "   - Cota teórica máxima de pérdida: %d" % rv2.perdida_teorica_max,
        ]
    else:
        lineas += [
            "   - Con el voraz ponderado (costo %s > B = %d) NO alcanza el presupuesto para acelerar."
            % (_g(rv2.costo_voraz_auditoria), rv2.B_conjunto),
            "   - Pérdida real de ahorro respecto al óptimo: %d (todo el ahorro óptimo %d se pierde por infactibilidad)"
            % (rv2.ahorro_exacto, rv2.ahorro_exacto),
        ]

    if rv2.reglas:
        lineas += ["", "4. Reglas de reparto del presupuesto (referencia exacta: duración %d):" % rv2.duracion_final]
        for p in rv2.reglas:
            lineas += ["", "   Regla %d" % p.regla]
            lineas += ["     %s" % paso for paso in p.pasos]
            if p.duracion is None:
                lineas.append("     Resultado: no hay un plan que quepa en B.")
                continue
            lineas += [
                "     Interacciones auditadas: %s" % ", ".join(etq_aud(k) for k in p.J),
                "     Etapas aceleradas: %s" % (", ".join(etq_p1(i) for i in p.aceleradas) or "ninguna"),
                "     Costo: auditoría %g + aceleración %d = %g de B = %d"
                % (p.costo_auditoria, p.costo_aceleracion,
                   p.costo_auditoria + p.costo_aceleracion, rv2.B_conjunto),
                "     Duración final: %d" % p.duracion,
            ]

    lineas.append("")
    lineas.append("Tiempo total Variante 2 (a* + DP): %.6f s" % rv2.tiempo_s)

    if rv2.tabla_dp is not None and inst_p1 is not None:
        lineas += ["", "Decisiones de la DP (sobre presupuesto restante B_dp = %d):" % rv2.B_restante_exacto]
        lineas.append(formatear_decisiones(rv2.tabla_dp, inst_p1.c, inst_p1.d, rv2.B_restante_exacto, etq_p1))
        if rv2.B_restante_exacto <= B_MAX_TABLA:
            lineas += [
                "",
                "Tabla DP (b = 0..%d):" % rv2.B_restante_exacto,
                formatear_tabla(rv2.tabla_dp),
            ]
    return "\n".join(lineas)