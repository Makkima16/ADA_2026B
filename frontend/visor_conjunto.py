"""Datos de la Variante 2 (presupuesto conjunto de aceleración y auditoría) para el visor (página /conjunto).

No contiene lógica del problema: lee con `aceleracion.lectura_variante2`, resuelve con
`aceleracion.variante2.resolver_variante2` y toma la evidencia de `aceleracion.traza_variante2`.
La versión principal es «solo completas» (un costo a_j por interacción); si el caso trae
variaciones parciales, también se resuelve la versión «con parciales» para comparar.
"""

import tempfile
from functools import lru_cache
from pathlib import Path

from aceleracion.variante2_presupuesto.lectura_variante2 import leer_instancia_variante2, trae_datos
from aceleracion.variante2_presupuesto.traza_variante2 import formatear_variante2
from aceleracion.variante2_presupuesto.variante2 import resolver_variante2

RAIZ = Path(__file__).resolve().parents[1]
CASO_SEGUNDA_ENTREGA = RAIZ / "data" / "data-segunda-entrega" / "g3" / "variante_2.json"
CASO_DOCENTE = RAIZ / "casos" / "entrada_G3_mochila_20_nodos.json"

# Tope de la tabla DP que se envía al navegador para dibujarla (con más, solo se envían las decisiones).
MAX_FILAS_TABLA = 60        # filas de la tabla (una por etapa, más la fila 0)
MAX_COLUMNAS_TABLA = 1000  # columnas de la tabla (una por unidad de presupuesto restante)


def _numero(x):
    """int si el valor es entero (para no mostrar 7.0 en la página)."""
    if isinstance(x, float) and x.is_integer():
        return int(x)
    return x


def _decisiones(rv2):
    """Reconstrucción de la DP, leída de la tabla ya calculada: `b` es el presupuesto restante."""
    inst, DP = rv2.instancia_p1, rv2.tabla_dp
    if DP is None or rv2.B_restante_exacto is None:
        return None
    aceleradas = set(rv2.aceleradas)
    decisiones = []
    b = rv2.B_restante_exacto
    for i in range(rv2.n, 0, -1):
        ci, di = inst.c[i - 1], inst.d[i - 1]
        acelerada = i in aceleradas
        decisiones.append({
            "i": i, "b": b, "valor": DP[i][b], "sin": DP[i - 1][b],
            "con": di + DP[i - 1][b - ci] if ci <= b else None,
            "acelerada": acelerada, "b_despues": b - ci if acelerada else b,
        })
        if acelerada:
            b -= ci
    return decisiones


def _tabla(rv2):
    """La tabla DP solo si es pequeña (máximo 60 filas y 1000 columnas)."""
    DP = rv2.tabla_dp
    if DP is None or len(DP) > MAX_FILAS_TABLA or len(DP[0]) > MAX_COLUMNAS_TABLA:
        return None
    return DP


def _sustentacion(rv2, etq_aud, etq_p1):
    """Planes de las tres reglas de la sustentación individual y la regla activa (REGLA)."""
    if not rv2.reglas:
        return None
    exacta = rv2.duracion_exacta if rv2.regla is not None else rv2.duracion_final
    return {
        "regla_activa": rv2.regla,
        "duracion_exacta": exacta,
        "reglas": [{
            "regla": p.regla,
            "J": [etq_aud(k) for k in p.J],
            "costo_auditoria": _numero(p.costo_auditoria),
            "aceleradas": [etq_p1(i) for i in p.aceleradas],
            "costo_aceleracion": p.costo_aceleracion,
            "duracion": p.duracion,
            "pasos": list(p.pasos),
        } for p in rv2.reglas],
    }


def _version(rv2) -> dict:
    """Serializa un ResultadoVariante2: todo lo que muestra la página sale de resolver_variante2."""
    op = rv2.opciones_auditoria
    etq_aud = op.instancia.etiqueta_interaccion
    etq_p1 = rv2.instancia_p1.etiqueta_etapa
    return {
        "nombre": rv2.nombre,
        "version": rv2.version_auditoria,
        "n": rv2.n, "r": rv2.r, "q": rv2.q, "B": rv2.B_conjunto,
        "ids": [etq_p1(i) for i in range(1, rv2.n + 1)],
        "t": list(rv2.instancia_p1.t), "c": list(rv2.instancia_p1.c), "d": list(rv2.instancia_p1.d),
        "opciones": [{"etiqueta": etq_aud(k), "costo": _numero(op.costos[k - 1]), "tipo": op.tipo[k - 1]}
                     for k in range(1, rv2.q + 1)],
        "hay_solucion": rv2.hay_solucion,
        "motivo_sin_solucion": rv2.motivo_sin_solucion,
        "a_estrella": _numero(rv2.a_estrella),
        "metodo_a_estrella": rv2.metodo_a_estrella,
        "J_optimo": list(rv2.J_optimo or []),
        "J_voraz": list(rv2.J_voraz or []),
        "costo_voraz": _numero(rv2.costo_voraz_auditoria),
        "gasto_maximo_voraz": _numero(rv2.cota_Hd * rv2.a_estrella) if rv2.a_estrella is not None else None,
        "cota_Hd": rv2.cota_Hd,
        "hay_solucion_voraz": rv2.hay_solucion_voraz,
        "B_restante": rv2.B_restante_exacto,
        "aceleradas": list(rv2.aceleradas),
        "costo_aceleracion": rv2.costo_aceleracion,
        "ahorro": rv2.ahorro_exacto,
        "duracion_original": rv2.duracion_original,
        "duracion_final": rv2.duracion_final,
        "B_restante_voraz": rv2.B_restante_voraz,
        "ahorro_con_voraz": rv2.ahorro_con_voraz,
        "perdida_real": rv2.perdida_real,
        "perdida_maxima": rv2.perdida_teorica_max,
        "decisiones": _decisiones(rv2),
        "tabla_dp": _tabla(rv2),
        "tiempo_s": rv2.tiempo_s,
        "evidencia": formatear_variante2(rv2),
        "sustentacion": _sustentacion(rv2, etq_aud, etq_p1),
    }


def analizar(texto, nombre):
    """Lee y resuelve el caso; devuelve lo que dibuja la página. Lanza ValueError si el caso no sirve."""
    with tempfile.TemporaryDirectory(prefix="frontend_conjunto_") as directorio:
        camino = Path(directorio) / ("%s.json" % nombre)
        camino.write_text(texto, encoding="utf-8")
        inst = leer_instancia_variante2(camino)
    if inst is None:
        raise ValueError(
            "el caso no trae 'parametros.presupuesto_conjunto_aceleracion_y_auditoria': no es un caso de la Variante 2"
        )
    completas = inst.opciones_auditoria.solo_completas()
    salida = _version(resolver_variante2(inst.instancia_p1, completas, inst.B_conjunto))
    salida["n_parciales"] = inst.opciones_auditoria.n_parciales
    if inst.opciones_auditoria.hay_parcial:
        salida["parciales"] = _version(
            resolver_variante2(inst.instancia_p1, inst.opciones_auditoria, inst.B_conjunto)
        )
    return salida


@lru_cache(maxsize=1)
def ejemplos():
    """Casos listos para abrir: el de la segunda entrega y el de la profesora (solo si traen presupuesto conjunto)."""
    lista = []
    if CASO_SEGUNDA_ENTREGA.is_file() and trae_datos(CASO_SEGUNDA_ENTREGA):
        lista.append({"nombre": CASO_SEGUNDA_ENTREGA.stem, "titulo": "Datos de la segunda entrega",
                      "descripcion": "El caso de la variante del presupuesto conjunto (10 etapas y 6 categorías de riesgo)",
                      "texto": CASO_SEGUNDA_ENTREGA.read_text(encoding="utf-8")})
    if CASO_DOCENTE.is_file() and trae_datos(CASO_DOCENTE):
        lista.append({"nombre": CASO_DOCENTE.stem, "titulo": "Caso de la profesora",
                      "descripcion": "20 etapas en cadena con costos de auditoría y presupuesto conjunto",
                      "texto": CASO_DOCENTE.read_text(encoding="utf-8")})
    return tuple(lista)
