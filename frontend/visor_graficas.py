"""Datos de la página /graficas del visor: «¿Los tiempos cumplen la teoría?».

No mide ni recalcula ningún algoritmo: SOLO LEE los archivos que ya generan los
scripts experimento_graficas.py. Si falta un archivo, la gráfica llega con
disponible = false y un mensaje que dice cómo generarlo.

Fuentes (rutas relativas a la raíz del proyecto):
  resultados/mediciones/parte1_tiempo_vs_n.json y parte1_tiempo_vs_B.json    -> src/aceleracion/experimento_graficas.py
  resultados/mediciones/variante2_perdida_vs_B.json                          -> src/aceleracion/experimento_graficas.py
  resultados/mediciones/v3_exacto.json, v3_heuristica.json, v3_brecha.json   -> src/cadena_paralela/experimento_graficas.py
  resultados/mediciones/parte2_tiempo.json y parte2_razon.json               -> src/auditoria/experimento_graficas.py
    (respaldo, si faltan: pruebas/resultados_propios/parte2_graficas/tiempos.csv y resumen.json)
  resultados/mediciones/variante1_tiempo.json y variante1_razon.json         -> src/auditoria/experimento_graficas_variante1.py

`python3 run_all.py --casos casos/ data/data-segunda-entrega/g3/ --salida resultados/` vacía
resultados/mediciones/ y corre todos esos experimentos de una vez.

Cada gráfica lleva su semilla y la versión del código con la que se midió
(los JSON de resultados/mediciones/ la traen; los CSV de pruebas/ no).

Uso: `datos()` devuelve todo lo que dibuja la página; `datos(otra_raiz)` se usa
en las pruebas con una carpeta temporal.
"""

import csv
import json
import statistics
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

ARCHIVOS = {
    "p1_n": "resultados/mediciones/parte1_tiempo_vs_n.json",
    "p1_b": "resultados/mediciones/parte1_tiempo_vs_B.json",
    "v2": "resultados/mediciones/variante2_perdida_vs_B.json",
    "v3_exacto": "resultados/mediciones/v3_exacto.json",
    "v3_heuristica": "resultados/mediciones/v3_heuristica.json",
    "v3_brecha": "resultados/mediciones/v3_brecha.json",
    "p2_tiempo": "resultados/mediciones/parte2_tiempo.json",
    "p2_razon": "resultados/mediciones/parte2_razon.json",
    "p2_tiempos": "pruebas/resultados_propios/parte2_graficas/tiempos.csv",
    "p2_resumen": "pruebas/resultados_propios/parte2_graficas/resumen.json",
    "v1_tiempo": "resultados/mediciones/variante1_tiempo.json",
    "v1_razon": "resultados/mediciones/variante1_razon.json",
}

COMANDO_ACCELERACION = "python3 src/aceleracion/experimento_graficas.py"
COMANDO_AUDITORIA = "python3 src/auditoria/experimento_graficas.py"
COMANDO_PARALELA = "python3 src/cadena_paralela/experimento_graficas.py"
COMANDO_V1 = "python3 src/auditoria/experimento_graficas_variante1.py"

# Colores fijos de serie en todas las gráficas (los usa la página tal cual).
COLOR_MEDIDO = "#4E7A1E"
COLOR_TEORICO = "#2A6FB0"
COLOR_TERCERO = "#B5571E"
COLOR_CUARTO = "#7D3C98"

ETIQUETAS_FAMILIA = {"ralo": "Rala", "medio": "Media", "denso": "Densa",
                     "total": "Total (las tres familias)"}

# Nombres llanos para los casos de la Variante 2 (las claves son los nombres crudos del archivo de datos).
NOMBRES_CASO = {"sintetico_brecha": "Caso de ejemplo inventado",
                "caso_profesora_completas": "Caso de la profesora, solo auditorías completas",
                "caso_profesora_parciales": "Caso de la profesora, con auditorías parciales"}


def _leer_json(ruta: Path):
    """El JSON como diccionario, o None si falta o no se puede leer."""
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _leer_filas_csv(ruta: Path):
    """Filas del CSV con números ya convertidos, o None si falta. Conserva el orden del archivo."""
    try:
        with ruta.open(newline="", encoding="utf-8") as f:
            filas = list(csv.DictReader(f))
    except OSError:
        return None
    salida = []
    for fila in filas:
        punto = {}
        for clave, valor in fila.items():
            if valor is None:
                continue
            try:
                punto[clave] = int(valor)
            except (TypeError, ValueError):
                try:
                    punto[clave] = float(valor)
                except (TypeError, ValueError):
                    punto[clave] = valor
        salida.append(punto)
    return salida


def _fmt(valor: float) -> str:
    """Número corto con coma decimal, nunca en notación científica (para las notas cotidianas)."""
    texto = "%.4g" % valor
    if "e" in texto or "E" in texto:
        texto = ("%.15f" % valor).rstrip("0").rstrip(".") or "0"
    return texto.replace(".", ",")


def _fmt_pct(valor: float) -> str:
    return ("%.1f" % valor).replace(".", ",") + " %"


def _conclusion_tiempo(puntos, nombre_x="el tamaño") -> str:
    """Frase corta y llana con la conclusión de los tiempos medidos, calculada de los puntos.

    No afirma que la teoría se cumpla ni inventa causas: si el cociente medido baja
    al crecer el tamaño, la fórmula queda como un tope; si sube, dice cuánto sube.
    """
    if len(puntos) < 2:
        return "Con estos datos, el tiempo medido queda cerca de la curva teórica."
    primero, ultimo = puntos[0], puntos[-1]
    if ultimo["cociente"] < primero["cociente"]:
        return "La fórmula es un tope: tardar menos que el tope no la contradice."
    if ultimo["cociente"] > primero["cociente"]:
        subida = (ultimo["cociente"] - primero["cociente"]) / primero["cociente"] * 100
        return ("Al crecer %s, el cociente entre el tiempo medido y la fórmula sube un %s %% "
                "(de %s a %s nanosegundos por unidad de trabajo)."
                % (nombre_x, _fmt(subida), _fmt(primero["cociente"] * 1e9), _fmt(ultimo["cociente"] * 1e9)))
    return "El tiempo medido acompaña a la fórmula: el cociente entre los dos se mantiene casi igual."


def _no_disponible(id_grafica: str, titulo: str, archivo: str, comando: str) -> dict:
    """Gráfica que no se puede dibujar porque falta su archivo de datos."""
    return {"id": id_grafica, "titulo": titulo, "disponible": False, "eje_x": None, "eje_y": None,
            "fuente": archivo, "semilla": None, "version": None, "series": [], "filas": [],
            "mensaje": "Falta %s. Genera los datos con: %s" % (archivo, comando)}


def _seccion(titulo: str, graficas: dict, mensaje=None) -> dict:
    return {"titulo": titulo, "disponible": any(g.get("disponible") for g in graficas.values()),
            "mensaje": mensaje, "graficas": graficas}


def _nota_cociente(por_serie: dict) -> str:
    """Frase cotidiana sobre el cociente tiempo ÷ trabajo teórico, calculada de los datos.

    `por_serie` mapea nombre de serie -> {"mediana", "minimo", "maximo", "primero",
    "ultimo"} del cociente, ya en nanosegundos por unidad de trabajo. No afirma que
    la teoría se cumple: dice entre qué valores queda el cociente y qué tanto cambia.
    """
    todos = [c for e in por_serie.values() for c in (e["minimo"], e["maximo"])]
    minimo, maximo = min(todos), max(todos)
    partes = ["Mira primero la línea discontinua: es la curva teórica, que se obtiene multiplicando el "
              "valor teórico por la mediana de los cocientes tiempo ÷ valor teórico, así que la "
              "constante se ajusta a los datos."]
    if len(por_serie) == 1:
        e = next(iter(por_serie.values()))
        partes.append("El cociente queda entre %s y %s nanosegundos por unidad de trabajo (mediana %s)."
                      % (_fmt(e["minimo"]), _fmt(e["maximo"]), _fmt(e["mediana"])))
    else:
        rango = ", ".join("%s: entre %s y %s" % (n, _fmt(e["minimo"]), _fmt(e["maximo"]))
                          for n, e in por_serie.items())
        partes.append("El cociente por serie queda así (nanosegundos por unidad de trabajo) — %s." % rango)
    if minimo > 0 and maximo / minimo > 1.1:
        nombre, peor = max(por_serie.items(), key=lambda p: abs(p[1]["ultimo"] - p[1]["primero"]))
        primera, ultima = peor["primero"], peor["ultimo"]
        donde = ("En la serie «%s»" % nombre) if len(por_serie) > 1 else "En esta gráfica"
        if primera == ultima:
            partes.append("%s la constante no es exactamente fija: el cociente cambia de punto a punto "
                          "(varía entre %s y %s nanosegundos por unidad de trabajo)."
                          % (donde, _fmt(minimo), _fmt(maximo)))
        else:
            cambio = (ultima - primera) / primera * 100
            direccion = "sube" if cambio >= 0 else "baja"
            partes.append("%s la constante no es exactamente fija: del primer al último punto el cociente "
                          "%s un %s %%, de %s a %s nanosegundos por unidad de trabajo."
                          % (donde, direccion, _fmt(abs(cambio)), _fmt(primera), _fmt(ultima)))
    else:
        partes.append("La variación es pequeña: el cociente se ve casi plano en todo el rango, "
                      "así que en estos datos la constante se comporta como fija.")
    return " ".join(partes)


def _estadisticas_ns(cocientes: list) -> dict:
    """Mediana, extremos y valores primero/último del cociente, en ns por unidad de trabajo."""
    ns = [c * 1e9 for c in cocientes]
    return {"mediana": statistics.median(ns), "minimo": min(ns), "maximo": max(ns),
            "primero": ns[0], "ultimo": ns[-1]}


def _punto_tiempo(p: dict, x_clave: str) -> dict:
    """Un punto de gráfica de tiempo: x, tiempo en segundos, valor teórico y cociente."""
    cociente = p.get("cociente", p["tiempo_s"] / p["valor_teorico"])
    detalles = {k: v for k, v in p.items()
                if k not in (x_clave, "tiempo_s", "valor_teorico", "cociente", "tamano")}
    return {"x": p[x_clave], "tiempo_s": p["tiempo_s"], "valor_teorico": p["valor_teorico"],
            "cociente": cociente, "detalles": detalles}


def _grafico_tiempo(id_grafica: str, titulo: str, eje_x: str, archivo: str, datos_json,
                    comando: str, x_clave: str = "tamano") -> dict:
    """Gráfica de tiempo de una sola serie: panel A (medido + teórico) y panel B (cociente)."""
    if datos_json is None:
        return _no_disponible(id_grafica, titulo, archivo, comando)
    puntos = [_punto_tiempo(p, x_clave) for p in datos_json.get("puntos", [])
              if p.get("tiempo_s") is not None and p.get("valor_teorico")]
    if not puntos:
        return _no_disponible(id_grafica, titulo, archivo, comando)
    cocientes = [p["cociente"] for p in puntos]
    mediana = statistics.median(cocientes)
    serie = {"nombre": "Tiempo medido", "color": COLOR_MEDIDO, "puntos": puntos,
             "mediana_cociente": mediana, "cociente_min": min(cocientes), "cociente_max": max(cocientes)}
    return {
        "id": id_grafica, "tipo": "tiempo", "titulo": titulo,
        "eje_x": eje_x, "eje_y": "tiempo",
        "fuente": archivo, "comando": comando,
        "semilla": datos_json.get("semilla"), "version": datos_json.get("version"),
        "fijo": datos_json.get("parametro_fijo"),
        "disponible": True, "mensaje": None,
        "series": [serie],
        "filas": datos_json.get("puntos", []),
        "conclusion": _conclusion_tiempo(puntos),
        "nota": _nota_cociente({serie["nombre"]: _estadisticas_ns(cocientes)}),
    }


# ------------------------------------------------------------------ Parte 1

def _seccion_parte1(raiz: Path) -> dict:
    graficas = {
        "vs_n": _grafico_tiempo(
            "parte1_vs_n",
            "Parte 1 · Tiempo de la DP contra el número de etapas (n)",
            "n (número de etapas)", ARCHIVOS["p1_n"],
            _leer_json(raiz / ARCHIVOS["p1_n"]), COMANDO_ACCELERACION),
        "vs_B": _grafico_tiempo(
            "parte1_vs_B",
            "Parte 1 · Tiempo de la DP contra el presupuesto (B)",
            "B (presupuesto entero)", ARCHIVOS["p1_b"],
            _leer_json(raiz / ARCHIVOS["p1_b"]), COMANDO_ACCELERACION),
    }
    return _seccion("Parte 1 · Aceleración de la cadena (programación dinámica)", graficas)


# ------------------------------------------------------------------ Parte 2

def _filas_p2_desde_json(datos_json):
    """Los puntos de parte2_tiempo.json con las columnas del CSV de respaldo (o None si no hay puntos)."""
    puntos = (datos_json or {}).get("puntos") or []
    if not puntos:
        return None
    return [{"familia": p.get("familia", "familia"), "n": p.get("n", p.get("tamano")), "r": p.get("r"),
             "pasos": p.get("pasos"), "trabajo": p["valor_teorico"], "tiempo_s": p["tiempo_s"],
             "tiempo_por_trabajo": p.get("cociente", p["tiempo_s"] / p["valor_teorico"])} for p in puntos]


def _grafico_tiempo_voraz(raiz: Path) -> dict:
    """Tiempo del voraz contra el trabajo teórico n·r·min(n, r); una serie por familia.

    Lee resultados/mediciones/parte2_tiempo.json; si falta, el CSV de pruebas/ (respaldo).
    """
    titulo = "Parte 2 · Tiempo del voraz contra el trabajo teórico n · r · min(n, r)"
    datos_json = _leer_json(raiz / ARCHIVOS["p2_tiempo"])
    filas = _filas_p2_desde_json(datos_json)
    if filas:
        archivo, version = ARCHIVOS["p2_tiempo"], datos_json.get("version")
        resumen = datos_json
    else:
        archivo, version = ARCHIVOS["p2_tiempos"], None
        filas = _leer_filas_csv(raiz / archivo)
        if not filas:
            return _no_disponible("parte2_tiempo_voraz", titulo, ARCHIVOS["p2_tiempo"], COMANDO_AUDITORIA)
        resumen = _leer_json(raiz / ARCHIVOS["p2_resumen"]) or {}
    por_familia = {}
    for fila in filas:
        por_familia.setdefault(fila.get("familia", "familia"), []).append(fila)
    colores = (COLOR_MEDIDO, COLOR_TEORICO, COLOR_TERCERO)
    series, estadisticas = [], {}
    for i, (familia, filas_f) in enumerate(por_familia.items()):
        puntos = []
        for fila in filas_f:
            cociente = fila.get("tiempo_por_trabajo") or fila["tiempo_s"] / fila["trabajo"]
            puntos.append({"x": fila["trabajo"], "tiempo_s": fila["tiempo_s"],
                           "valor_teorico": fila["trabajo"], "cociente": cociente,
                           "detalles": {"familia": fila["familia"], "n": fila["n"], "r": fila["r"],
                                        "pasos": fila.get("pasos")}})
        cocientes = [p["cociente"] for p in puntos]
        nombre = {"aleatoria": "Aleatoria (n = r)", "peor": "Peor caso (r = 2n − 1)"}.get(familia, familia)
        series.append({"nombre": nombre, "color": colores[i % len(colores)], "puntos": puntos,
                       "mediana_cociente": statistics.median(cocientes),
                       "cociente_min": min(cocientes), "cociente_max": max(cocientes)})
        estadisticas[nombre] = _estadisticas_ns(cocientes)
    todos = sorted((p for s in series for p in s["puntos"]), key=lambda p: p["x"])
    return {
        "id": "parte2_tiempo_voraz", "tipo": "tiempo", "titulo": titulo,
        "eje_x": "trabajo teórico n · r · min(n, r)", "eje_y": "tiempo",
        "fuente": archivo, "comando": COMANDO_AUDITORIA,
        "semilla": resumen.get("semilla"), "version": version,
        "fijo": None, "disponible": True, "mensaje": None,
        "series": series, "filas": filas,
        "conclusion": _conclusion_tiempo(todos, "el trabajo teórico"),
        "nota": _nota_cociente(estadisticas),
    }


def _grafico_optimas(raiz: Path) -> dict:
    """Proporción de instancias en que el voraz da el óptimo, por familia, con la razón máxima frente a H(d)."""
    titulo = "Parte 2 · Proporción de instancias óptimas por familia"
    archivo = ARCHIVOS["p2_razon"]
    resumen = _leer_json(raiz / archivo)
    if not resumen or not resumen.get("resumen"):
        archivo = ARCHIVOS["p2_resumen"]
        resumen = _leer_json(raiz / archivo)
    if not resumen or not resumen.get("resumen"):
        return _no_disponible("parte2_optimas", titulo, ARCHIVOS["p2_razon"], COMANDO_AUDITORIA)
    familias = []
    for clave, fila in resumen["resumen"].items():
        proporcion = fila["optimas"] / fila["instancias"] if fila["instancias"] else 0.0
        familias.append({"nombre": clave, "etiqueta": ETIQUETAS_FAMILIA.get(clave, clave),
                         "instancias": fila["instancias"], "optimas": fila["optimas"],
                         "proporcion": proporcion, "razon_maxima": fila["razon_maxima"],
                         "H_d_maxima": fila["H_d_maxima"], "superan_H_d": fila["superan_H_d"]})
    total = resumen["resumen"].get("total", {})
    superan = total.get("superan_H_d", sum(f["superan_H_d"] for f in familias))
    instancias = total.get("instancias", sum(f["instancias"] for f in familias if f["nombre"] != "total"))
    if superan == 0:
        cota = "En ninguna de las %s instancias la razón voraz/óptimo pasó de H(d)." % _fmt(instancias)
    else:
        cota = ("En %s de %s instancias la razón voraz/óptimo pasó de H(d): eso no debería pasar y "
                "conviene revisar los datos." % (_fmt(superan), _fmt(instancias)))
    sin_total = [f for f in familias if f["nombre"] != "total"]
    proporciones = [f["proporcion"] for f in sin_total]
    nota = ("Mira la altura de las barras: el voraz da el tamaño óptimo en entre %s y %s de las "
            "instancias según la familia. %s"
            % (_fmt_pct(min(proporciones) * 100), _fmt_pct(max(proporciones) * 100), cota))
    conclusion = ("El voraz da el tamaño óptimo en entre %s y %s de las instancias según la familia."
                  % (_fmt_pct(min(proporciones) * 100), _fmt_pct(max(proporciones) * 100)))
    return {
        "id": "parte2_optimas", "tipo": "barras_optimas", "titulo": titulo,
        "eje_x": "familia de instancias", "eje_y": "% de instancias con tamaño óptimo",
        "fuente": archivo, "comando": COMANDO_AUDITORIA,
        "semilla": resumen.get("semilla"), "version": resumen.get("version"),
        "instancias_por_familia": resumen.get("instancias_por_familia"),
        "disponible": True, "mensaje": None, "familias": familias,
        "filas": resumen["resumen"], "conclusion": conclusion, "nota": nota,
    }


def _seccion_parte2(raiz: Path) -> dict:
    graficas = {"tiempo_voraz": _grafico_tiempo_voraz(raiz), "optimas": _grafico_optimas(raiz)}
    return _seccion("Parte 2 · Cobertura mínima de auditoría (voraz)", graficas)


# ------------------------------------------------------------------ Variante 1

ETIQUETAS_VERSION = {"solo completas": "Solo completas", "con parciales": "Con parciales"}


TITULOS_FAMILIA_V1 = {"aleatoria": "familia aleatoria (n = r)", "peor": "peor caso (r = 2n − 1)"}


def _grafico_tiempo_v1(raiz: Path, familia: str) -> dict:
    """Tiempo del voraz ponderado contra el trabajo q·r·min(q, r) en una familia; una serie por versión."""
    archivo = ARCHIVOS["v1_tiempo"]
    titulo = ("Variante 1 · Tiempo del voraz ponderado contra q · r · min(q, r), %s"
              % TITULOS_FAMILIA_V1.get(familia, familia))
    id_grafica = "variante1_tiempo_%s" % familia
    datos_json = _leer_json(raiz / archivo)
    puntos_json = [p for p in ((datos_json or {}).get("puntos") or []) if p.get("familia", "aleatoria") == familia]
    if not puntos_json:
        return _no_disponible(id_grafica, titulo, archivo, COMANDO_V1)
    grupos = {}
    for p in puntos_json:
        grupos.setdefault((p.get("familia", "aleatoria"), p.get("version", "solo completas")), []).append(p)
    series, estadisticas = [], {}
    for i, (clave, pts) in enumerate(grupos.items()):
        nombre = ETIQUETAS_VERSION.get(clave[1], clave[1])
        puntos = [{"x": p["valor_teorico"], "tiempo_s": p["tiempo_s"], "valor_teorico": p["valor_teorico"],
                   "cociente": p.get("cociente", p["tiempo_s"] / p["valor_teorico"]),
                   "detalles": {k: p.get(k) for k in ("n", "r", "q", "pasos")}} for p in pts]
        puntos.sort(key=lambda p: p["x"])
        cocientes = [p["cociente"] for p in puntos]
        series.append({"nombre": nombre, "color": (COLOR_MEDIDO, COLOR_TERCERO)[i % 2], "puntos": puntos,
                       "mediana_cociente": statistics.median(cocientes),
                       "cociente_min": min(cocientes), "cociente_max": max(cocientes)})
        estadisticas[nombre] = _estadisticas_ns(cocientes)
    todos = sorted((p for s in series for p in s["puntos"]), key=lambda p: p["x"])
    return {
        "id": id_grafica, "tipo": "tiempo", "titulo": titulo,
        "eje_x": "trabajo teórico q · r · min(q, r)", "eje_y": "tiempo",
        "fuente": archivo, "comando": COMANDO_V1,
        "semilla": datos_json.get("semilla"), "version": datos_json.get("version"),
        "fijo": None, "disponible": True, "mensaje": None,
        "series": series, "filas": puntos_json,
        "conclusion": _conclusion_tiempo(todos, "el trabajo teórico"),
        "nota": _nota_cociente(estadisticas),
    }


def _grafico_razon_v1(raiz: Path) -> dict:
    """Razón máxima costo voraz / costo óptimo contra H(d), por versión, con la cota y = H(d)."""
    archivo = ARCHIVOS["v1_razon"]
    titulo = "Variante 1 · Razón costo del voraz ÷ costo óptimo contra H(d)"
    datos_json = _leer_json(raiz / archivo)
    por_d = (datos_json or {}).get("por_d") or {}
    if not por_d:
        return _no_disponible("variante1_razon", titulo, archivo, COMANDO_V1)
    series, filas = [], []
    colores = {"solo completas": COLOR_MEDIDO, "con parciales": COLOR_TERCERO}
    for version, grupos in por_d.items():
        etiqueta = ETIQUETAS_VERSION.get(version, version)
        series.append({"nombre": "Razón máxima, %s" % etiqueta.lower(), "color": colores.get(version, COLOR_CUARTO),
                       "puntos": [{"x": g["H_d"], "y": g["razon_maxima"]} for g in grupos]})
        for g in grupos:
            filas.append({"version": version, "d": g["d"], "H_d": g["H_d"], "instancias": g["instancias"],
                          "optimas": g["optimas"], "razon_media": g["razon_media"],
                          "razon_maxima": g["razon_maxima"], "superan_H_d": g["superan_H_d"]})
    hs = sorted({g["H_d"] for grupos in por_d.values() for g in grupos})
    series.append({"nombre": "Cota H(d)", "color": COLOR_TEORICO, "discontinua": True,
                   "puntos": [{"x": h, "y": h} for h in hs]})
    totales = {v: datos_json["por_version"][v]["total"] for v in datos_json.get("por_version", {})}
    superan = sum(t["superan_H_d"] for t in totales.values())
    instancias = sum(t["instancias"] for t in totales.values())
    partes = ["%s: óptimo en %s de %s (%s), razón máxima %s"
              % (ETIQUETAS_VERSION.get(v, v), _fmt(t["optimas"]), _fmt(t["instancias"]),
                 _fmt_pct(100.0 * t["optimas"] / t["instancias"]), _fmt(t["razon_maxima"])) for v, t in totales.items()]
    if superan == 0:
        conclusion = ("En ninguna de las %s mediciones la razón pasó de H(d): la cota de Chvátal (1979) se cumple "
                      "con solo completas y con parciales." % _fmt(instancias))
    else:
        conclusion = ("En %s de %s mediciones la razón pasó de H(d): eso no debería pasar y conviene revisar los datos."
                      % (_fmt(superan), _fmt(instancias)))
    nota = ("Mira la distancia entre cada línea con puntos y la discontinua: la línea discontinua es la cota H(d) "
            "y las otras son la peor razón medida para cada d. %s." % "; ".join(partes))
    return {
        "id": "variante1_razon", "tipo": "razon", "titulo": titulo,
        "eje_x": "H(d) = 1 + 1/2 + … + 1/d", "eje_y": "costo del voraz ÷ costo óptimo",
        "fuente": archivo, "comando": COMANDO_V1,
        "semilla": datos_json.get("semilla"), "version": datos_json.get("version"),
        "disponible": True, "mensaje": None, "series": series, "filas": filas,
        "conclusion": conclusion, "nota": nota,
    }


def _grafico_optimas_v1(raiz: Path, version: str) -> dict:
    """Proporción de instancias en que el voraz ponderado da el costo óptimo, por familia, en una versión."""
    archivo = ARCHIVOS["v1_razon"]
    corta = "completas" if version == "solo completas" else "parciales"
    titulo = "Variante 1 · Proporción de instancias con costo óptimo (%s)" % version
    id_grafica = "variante1_optimas_%s" % corta
    datos_json = _leer_json(raiz / archivo)
    por_version = {k: v for k, v in ((datos_json or {}).get("por_version") or {}).items() if k == version}
    if not por_version:
        return _no_disponible(id_grafica, titulo, archivo, COMANDO_V1)
    familias, filas = [], {}
    for version, por_familia in por_version.items():
        for clave, fila in por_familia.items():
            if clave == "total":
                continue
            proporcion = fila["optimas"] / fila["instancias"] if fila["instancias"] else 0.0
            familias.append({"nombre": "%s_%s" % (clave, corta),
                             "etiqueta": ETIQUETAS_FAMILIA.get(clave, clave),
                             "instancias": fila["instancias"], "optimas": fila["optimas"], "proporcion": proporcion,
                             "razon_maxima": fila["razon_maxima"], "H_d_maxima": fila["H_d_maxima"],
                             "superan_H_d": fila["superan_H_d"]})
            filas["%s · %s" % (clave, version)] = fila
    proporciones = [f["proporcion"] for f in familias]
    conclusion = ("Con %s, el voraz ponderado da el costo óptimo en entre %s y %s de las instancias, según la familia."
                  % (version, _fmt_pct(min(proporciones) * 100), _fmt_pct(max(proporciones) * 100)))
    return {
        "id": id_grafica, "tipo": "barras_optimas", "titulo": titulo,
        "eje_x": "familia de instancias", "eje_y": "% de instancias con costo óptimo",
        "fuente": archivo, "comando": COMANDO_V1,
        "semilla": datos_json.get("semilla"), "version": datos_json.get("version"),
        "instancias_por_familia": datos_json.get("instancias_por_familia"),
        "disponible": True, "mensaje": None, "familias": familias, "filas": filas,
        "conclusion": conclusion, "nota": conclusion,
    }


def _seccion_variante1(raiz: Path) -> dict:
    graficas = {"tiempo_aleatoria": _grafico_tiempo_v1(raiz, "aleatoria"),
                "tiempo_peor": _grafico_tiempo_v1(raiz, "peor"),
                "razon": _grafico_razon_v1(raiz),
                "optimas_completas": _grafico_optimas_v1(raiz, "solo completas"),
                "optimas_parciales": _grafico_optimas_v1(raiz, "con parciales")}
    mensaje = None
    if not any(g.get("disponible") for g in graficas.values()):
        mensaje = ("Aún no hay mediciones de la Variante 1. Genéralas con: %s (o con run_all.py, que corre "
                   "todos los experimentos)." % COMANDO_V1)
    return _seccion("Variante 1 · Auditoría ponderada por costo (voraz ponderado)", graficas, mensaje)


# ------------------------------------------------------------------ Variante 2

def _nota_variante2(filas: list) -> str:
    """Frase cotidiana sobre la pérdida real frente a la cota, calculada de los puntos."""
    comparables = [(f["perdida_real"], f["cota_teorica"]) for f in filas if f.get("hay_solucion_voraz")]
    if not comparables:
        return "En estos datos el voraz nunca cabe en el presupuesto restante, así que no hay pérdida que comparar."
    max_real = max(r for r, _ in comparables)
    fuera = sum(1 for r, c in comparables if r > c + 1e-9)
    if fuera == 0:
        base = ("Mira la distancia entre las dos líneas: la pérdida real debería quedar por debajo de la "
                "cota teórica, y así pasa en todos los puntos donde el voraz cabe en el presupuesto "
                "(pérdida real máxima %s)." % _fmt(max_real))
    else:
        base = ("Mira la distancia entre las dos líneas: ojo, en %s de %s puntos la pérdida real pasa de "
                "la cota teórica; eso no debería pasar y conviene revisar los datos."
                % (_fmt(fuera), _fmt(len(comparables))))
    if comparables and max(c for _, c in comparables) > 0:
        base += " La cota llega hasta %s." % _fmt(max(c for _, c in comparables))
    return base


def _seccion_variante2(raiz: Path) -> dict:
    archivo = ARCHIVOS["v2"]
    datos_json = _leer_json(raiz / archivo)
    titulo = "Variante 2 · Presupuesto conjunto de aceleración y auditoría"
    if not datos_json or not datos_json.get("puntos"):
        mensaje = ("Falta %s. Genera los datos con: %s" % (archivo, COMANDO_ACCELERACION)
                   if datos_json is None else "%s no trae puntos." % archivo)
        return _seccion(titulo, {}, mensaje)
    por_caso = {}
    for fila in datos_json["puntos"]:
        por_caso.setdefault(fila.get("caso", "caso"), []).append(fila)
    graficas = {}
    for caso, filas in por_caso.items():
        comparables = [(f["perdida_real"], f["cota_teorica"]) for f in filas if f.get("hay_solucion_voraz")]
        if not comparables:
            conclusion = "En estos datos el método rápido nunca cabe en el presupuesto restante: no hay pérdida que comparar."
        elif all(r <= c + 1e-9 for r, c in comparables):
            conclusion = "La pérdida real del método rápido quedó por debajo de la cota teórica en todos los puntos medidos."
        else:
            fuera_c = sum(1 for r, c in comparables if r > c + 1e-9)
            conclusion = "En %s de %s puntos la pérdida real pasa de la cota teórica." % (_fmt(fuera_c), _fmt(len(comparables)))
        graficas[caso] = {
            "id": "variante2_%s" % caso, "tipo": "perdida",
            "titulo": "Variante 2 · %s: pérdida real y cota teórica contra B" % NOMBRES_CASO.get(caso, caso),
            "eje_x": "B (presupuesto conjunto)", "eje_y": "pérdida de ahorro (unidades de tiempo)",
            "fuente": archivo, "comando": COMANDO_ACCELERACION,
            "semilla": datos_json.get("semilla"), "version": datos_json.get("version"),
            "fijo": None, "disponible": True, "mensaje": None,
            "series": [
                {"nombre": "Pérdida real", "color": COLOR_MEDIDO,
                 "puntos": [{"x": f["B"], "y": f["perdida_real"]} for f in filas]},
                {"nombre": "Cota teórica (H(d))", "color": COLOR_TEORICO, "discontinua": True,
                 "puntos": [{"x": f["B"], "y": f["cota_teorica"]} for f in filas]},
            ],
            "filas": filas,
            "conclusion": conclusion,
            "nota": _nota_variante2(filas),
        }
    return _seccion(titulo, graficas)


# ------------------------------------------------------------------ Variante 3

def _grafico_brecha(id_grafica: str, titulo: str, eje_y: str, campo: str, color: str,
                    archivo: str, datos_json, comando: str, porcentaje: bool = False) -> dict:
    """Gráfica de un campo de v3_brecha contra n (porcentaje o razón)."""
    if datos_json is None:
        return _no_disponible(id_grafica, titulo, archivo, comando)
    puntos = [{"x": p["n"], "y": p[campo]} for p in datos_json.get("puntos", [])]
    if not puntos:
        return _no_disponible(id_grafica, titulo, archivo, comando)
    valores = [p["y"] for p in puntos]
    instancias = _fmt(datos_json["puntos"][0].get("instancias", 0))
    if porcentaje:
        nota = ("Mira la altura de los puntos: el porcentaje queda entre %s y %s según n "
                "(%s instancias por punto)." % (_fmt_pct(min(valores)), _fmt_pct(max(valores)), instancias))
        conclusion = "El porcentaje queda entre %s y %s según n." % (_fmt_pct(min(valores)), _fmt_pct(max(valores)))
    else:
        nota = ("Mira la altura de los puntos: el valor queda entre %s y %s según n "
                "(%s instancias por punto)." % (_fmt(min(valores)), _fmt(max(valores)), instancias))
        conclusion = "El valor queda entre %s y %s según n." % (_fmt(min(valores)), _fmt(max(valores)))
    return {
        "id": id_grafica, "tipo": "puntos", "titulo": titulo,
        "eje_x": "n (número de etapas)", "eje_y": eje_y,
        "fuente": archivo, "comando": comando,
        "semilla": datos_json.get("semilla"), "version": datos_json.get("version"),
        "disponible": True, "mensaje": None,
        "series": [{"nombre": titulo.split("·")[-1].strip(), "color": color, "puntos": puntos}],
        "filas": datos_json.get("puntos", []), "conclusion": conclusion, "nota": nota,
    }


def _grafico_exacto_vs_heuristica(archivo: str, datos_json, comando: str) -> dict:
    """Tiempos del exacto y de la heurística en las mismas instancias (eje logarítmico)."""
    titulo = "Variante 3 · Tiempo del exacto contra el de la heurística"
    if datos_json is None:
        return _no_disponible("v3_exacto_vs_heuristica", titulo, archivo, comando)
    puntos = [{"x": p["n"], "tiempo_exacto_s": p["tiempo_exacto_s"],
               "tiempo_heuristica_s": p["tiempo_heuristica_s"]}
              for p in datos_json.get("puntos", [])]
    if not puntos:
        return _no_disponible("v3_exacto_vs_heuristica", titulo, archivo, comando)
    peor = max(puntos, key=lambda p: p["tiempo_exacto_s"] / max(p["tiempo_heuristica_s"], 1e-12))
    veces = peor["tiempo_exacto_s"] / max(peor["tiempo_heuristica_s"], 1e-12)
    nota = ("Mira la separación entre las dos líneas: en estos datos el exacto llega a tardar %s veces "
            "más que la heurística (con n = %s). La escala es logarítmica para que se vean los dos."
            % (_fmt(veces), _fmt(peor["x"])))
    conclusion = ("En estos datos el algoritmo exacto llega a tardar %s veces más que la heurística (con n = %s)."
                  % (_fmt(veces), _fmt(peor["x"])))
    return {
        "id": "v3_exacto_vs_heuristica", "tipo": "comparacion_log", "titulo": titulo,
        "eje_x": "n (número de etapas)", "eje_y": "tiempo (escala logarítmica)",
        "fuente": archivo, "comando": comando,
        "semilla": datos_json.get("semilla"), "version": datos_json.get("version"),
        "disponible": True, "mensaje": None,
        "series": [
            {"nombre": "Exacto", "color": COLOR_TEORICO,
             "puntos": [{"x": p["x"], "y": p["tiempo_exacto_s"]} for p in puntos]},
            {"nombre": "Heurística", "color": COLOR_MEDIDO,
             "puntos": [{"x": p["x"], "y": p["tiempo_heuristica_s"]} for p in puntos]},
        ],
        "filas": datos_json.get("puntos", []), "conclusion": conclusion, "nota": nota,
    }


def _seccion_variante3(raiz: Path) -> dict:
    exacto = _leer_json(raiz / ARCHIVOS["v3_exacto"])
    heuristica = _leer_json(raiz / ARCHIVOS["v3_heuristica"])
    brecha = _leer_json(raiz / ARCHIVOS["v3_brecha"])
    graficas = {
        "exacto": _grafico_tiempo(
            "v3_exacto", "Variante 3 · Tiempo del algoritmo exacto contra n",
            "n (número de etapas)", ARCHIVOS["v3_exacto"], exacto, COMANDO_PARALELA, x_clave="n"),
        "heuristica": _grafico_tiempo(
            "v3_heuristica", "Variante 3 · Tiempo de la heurística contra n",
            "n (número de etapas)", ARCHIVOS["v3_heuristica"], heuristica, COMANDO_PARALELA, x_clave="n"),
        "porcentaje_optimo": _grafico_brecha(
            "v3_porcentaje_optimo", "Variante 3 · Porcentaje de veces que la heurística da el óptimo",
            "% de instancias con duración óptima", "porcentaje_optimo", COLOR_MEDIDO,
            ARCHIVOS["v3_brecha"], brecha, COMANDO_PARALELA, porcentaje=True),
        "razon_media": _grafico_brecha(
            "v3_razon_media", "Variante 3 · Razón media duración heurística ÷ duración óptima",
            "razón media", "razon_media", COLOR_MEDIDO,
            ARCHIVOS["v3_brecha"], brecha, COMANDO_PARALELA),
        "razon_maxima": _grafico_brecha(
            "v3_razon_maxima", "Variante 3 · Razón máxima duración heurística ÷ duración óptima",
            "razón máxima", "razon_maxima", COLOR_TERCERO,
            ARCHIVOS["v3_brecha"], brecha, COMANDO_PARALELA),
        "exacto_vs_heuristica": _grafico_exacto_vs_heuristica(ARCHIVOS["v3_brecha"], brecha, COMANDO_PARALELA),
    }
    return _seccion("Variante 3 · Etapas en paralelo (DAG)", graficas)


# ---------------------------------------------------------------------- API

def datos(raiz=None) -> dict:
    """Todo lo que dibuja la página /graficas. `raiz` permite leer otra carpeta (pruebas)."""
    base = Path(raiz) if raiz is not None else RAIZ
    return {"partes": {
        "parte1": _seccion_parte1(base),
        "parte2": _seccion_parte2(base),
        "variante1": _seccion_variante1(base),
        "variante2": _seccion_variante2(base),
        "variante3": _seccion_variante3(base),
    }}
