"""Pruebas del visor local: datos de la página /graficas (frontend/visor_graficas.py).

Se usa una carpeta temporal con archivos de ejemplo para no depender de los
resultados reales del proyecto (que se regeneran y cambian de máquina).
"""

import json
import statistics
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "frontend"))
import visor_graficas  # noqa: E402


def _escribir_json(raiz: Path, ruta: str, contenido: dict) -> None:
    camino = raiz / ruta
    camino.parent.mkdir(parents=True, exist_ok=True)
    camino.write_text(json.dumps(contenido, ensure_ascii=False), encoding="utf-8")


def _raiz_completa(tmp_path: Path) -> Path:
    """Carpeta temporal con un archivo mínimo de cada fuente, con el esquema real."""
    _escribir_json(tmp_path, "resultados/mediciones/parte1_tiempo_vs_n.json", {
        "algoritmo": "DP_Parte1_vs_n", "semilla": 2026, "parametro_fijo": {"B": 500},
        "puntos": [
            {"tamano": 20, "tiempo_s": 0.001, "valor_teorico": 10000, "cociente": 1e-07},
            {"tamano": 40, "tiempo_s": 0.002, "valor_teorico": 20000, "cociente": 1e-07},
        ],
        "version": "abc1234",
    })
    _escribir_json(tmp_path, "resultados/mediciones/parte1_tiempo_vs_B.json", {
        "algoritmo": "DP_Parte1_vs_B", "semilla": 2026, "parametro_fijo": {"n": 200},
        "puntos": [{"tamano": 50, "tiempo_s": 0.001, "valor_teorico": 10000, "cociente": 1e-07}],
        "version": "abc1234",
    })
    _escribir_json(tmp_path, "resultados/mediciones/variante2_perdida_vs_B.json", {
        "algoritmo": "Variante2_Presupuesto_Conjunto", "semilla": 2026,
        "puntos": [
            {"caso": "sintetico_brecha", "B": 20, "a_estrella": 14, "costo_voraz": 17,
             "hay_solucion_voraz": True, "ahorro_exacto": 14, "ahorro_con_voraz": 8,
             "perdida_real": 6, "cota_teorica": 14, "H_d": 2.28, "tiempo_s": 0.0001},
            {"caso": "sintetico_brecha", "B": 26, "a_estrella": 14, "costo_voraz": 17,
             "hay_solucion_voraz": True, "ahorro_exacto": 41, "ahorro_con_voraz": 27,
             "perdida_real": 14, "cota_teorica": 41, "H_d": 2.28, "tiempo_s": 0.0001},
            {"caso": "caso_profesora_completas", "B": 45, "a_estrella": 26, "costo_voraz": 27,
             "hay_solucion_voraz": True, "ahorro_exacto": 14, "ahorro_con_voraz": 14,
             "perdida_real": 0, "cota_teorica": 14, "H_d": 2.08, "tiempo_s": 0.0005},
        ],
        "version": "abc1234",
    })
    for nombre, algoritmo, puntos in (
        ("v3_exacto.json", "exacto",
         [{"n": 8, "m": 9, "tamano": 8, "tiempo_s": 0.001, "valor_teorico": 4352, "cociente": 2.3e-07}]),
        ("v3_heuristica.json", "heuristica",
         [{"n": 50, "m": 122, "pasos": 14, "tamano": 50, "tiempo_s": 0.0005,
           "valor_teorico": 8600, "cociente": 6e-08}]),
    ):
        _escribir_json(tmp_path, "resultados/mediciones/" + nombre,
                       {"algoritmo": algoritmo, "semilla": 2026, "puntos": puntos, "version": "abc1234"})
    _escribir_json(tmp_path, "resultados/mediciones/v3_brecha.json", {
        "algoritmo": "exacto_vs_heuristica", "semilla": 2026,
        "puntos": [{"n": 6, "instancias": 200, "porcentaje_optimo": 91.5, "razon_media": 1.01,
                    "razon_maxima": 1.35, "tiempo_exacto_s": 0.00015, "tiempo_heuristica_s": 2.7e-05}],
        "version": "abc1234",
    })
    _escribir_json(tmp_path, "resultados/mediciones/parte2_tiempo.json", {
        "semilla": 2026, "version": "abc1234", "puntos": [
            {"familia": "aleatoria", "n": 20, "r": 20, "pasos": 10, "trabajo": 8000, "tiempo_s": 0.00007,
             "tiempo_por_trabajo": 8.75e-09},
            {"familia": "peor", "n": 20, "r": 39, "pasos": 20, "trabajo": 15600, "tiempo_s": 0.00016,
             "tiempo_por_trabajo": 1.025e-08}]})
    resumen = {"instancias": 3000, "optimas": 2864, "razon_media": 1.011, "razon_maxima": 1.6,
               "superan_H_d": 0, "H_d_maxima": 2.93}
    _escribir_json(tmp_path, "resultados/mediciones/parte2_razon.json", {
        "semilla": 2026, "instancias_por_familia": 3000, "resumen": {"ralo": resumen, "total": resumen}})
    return tmp_path


def test_datos_completos(tmp_path):
    """Con todos los archivos presentes, cada parte llega con sus gráficas y su semilla/versión."""
    d = visor_graficas.datos(_raiz_completa(tmp_path))
    partes = d["partes"]

    # Parte 1: mediana de los cocientes y semilla/versión del JSON.
    p1 = partes["parte1"]
    assert p1["disponible"] is True
    vs_n = p1["graficas"]["vs_n"]
    assert vs_n["disponible"] is True
    assert vs_n["semilla"] == 2026
    assert vs_n["version"] == "abc1234"
    assert vs_n["fijo"] == {"B": 500}
    serie = vs_n["series"][0]
    assert [p["x"] for p in serie["puntos"]] == [20, 40]
    assert serie["mediana_cociente"] == pytest.approx(1e-07)
    assert serie["cociente_min"] == pytest.approx(1e-07)
    assert vs_n["nota"]

    # Parte 2: una serie por familia del CSV y las familias del resumen.
    p2 = partes["parte2"]
    assert p2["disponible"] is True
    tiempo = p2["graficas"]["tiempo_voraz"]
    assert [s["nombre"] for s in tiempo["series"]] == ["Aleatoria (n = r)", "Peor caso (r = 2n − 1)"]
    assert [p["x"] for p in tiempo["series"][0]["puntos"]] == [8000]
    assert tiempo["series"][0]["mediana_cociente"] == pytest.approx(8.75e-09)
    optimas = p2["graficas"]["optimas"]
    assert optimas["semilla"] == 2026
    assert optimas["familias"][0]["proporcion"] == pytest.approx(2864 / 3000)
    assert optimas["familias"][0]["razon_maxima"] == 1.6
    assert optimas["nota"]

    # Variante 1 y 4: sin sus archivos, cada gráfica dice cuál falta.
    assert partes["variante1"]["disponible"] is False
    assert "variante1_tiempo.json" in partes["variante1"]["graficas"]["tiempo_voraz"]["mensaje"]
    assert partes["variante4"]["disponible"] is False

    # Variante 2: una gráfica por caso, sin mezclarlos, con pérdida real y cota.
    v2 = partes["variante2"]["graficas"]
    assert set(v2) == {"sintetico_brecha", "caso_profesora_completas"}
    assert [s["nombre"] for s in v2["sintetico_brecha"]["series"]] == ["Pérdida real", "Cota teórica (H(d))"]
    assert [p["y"] for p in v2["sintetico_brecha"]["series"][0]["puntos"]] == [6, 14]
    assert v2["sintetico_brecha"]["version"] == "abc1234"

    # Variante 3: las seis gráficas, con semilla y versión.
    v3 = partes["variante3"]["graficas"]
    assert set(v3) == {"exacto", "heuristica", "porcentaje_optimo", "razon_media",
                       "razon_maxima", "exacto_vs_heuristica"}
    assert all(g["disponible"] for g in v3.values())
    assert v3["porcentaje_optimo"]["series"][0]["puntos"][0]["y"] == 91.5
    assert v3["exacto_vs_heuristica"]["tipo"] == "comparacion_log"
    assert v3["exacto"]["semilla"] == 2026


def test_datos_faltantes(tmp_path):
    """Con la carpeta vacía, cada gráfica dice qué archivo falta y con qué comando se genera."""
    d = visor_graficas.datos(tmp_path)
    partes = d["partes"]

    p1 = partes["parte1"]["graficas"]["vs_n"]
    assert p1["disponible"] is False
    assert "resultados/mediciones/parte1_tiempo_vs_n.json" in p1["mensaje"]
    assert "python3 src/aceleracion/base/experimento_graficas.py" in p1["mensaje"]

    assert partes["parte1"]["disponible"] is False
    assert partes["parte2"]["disponible"] is False
    assert "parte2_tiempo.json" in partes["parte2"]["graficas"]["tiempo_voraz"]["mensaje"]
    assert "parte2_razon.json" in partes["parte2"]["graficas"]["optimas"]["mensaje"]

    assert partes["variante2"]["disponible"] is False
    assert "variante2_perdida_vs_B.json" in partes["variante2"]["mensaje"]

    v3 = partes["variante3"]["graficas"]
    assert "v3_exacto.json" in v3["exacto"]["mensaje"]
    assert "v3_heuristica.json" in v3["heuristica"]["mensaje"]
    for clave in ("porcentaje_optimo", "razon_media", "razon_maxima", "exacto_vs_heuristica"):
        assert "v3_brecha.json" in v3[clave]["mensaje"]
    assert "python3 src/aceleracion/variante3_paralelo/experimento_graficas.py" in v3["exacto"]["mensaje"]


def test_nota_avisa_variacion_grande():
    """Si el cociente cambia mucho (máx/mín > 1,1), la nota lo dice con porcentajes; no cuando es estable."""
    estable = visor_graficas._nota_cociente(
        {"s": {"mediana": 100.0, "minimo": 98.0, "maximo": 105.0, "primero": 100.0, "ultimo": 102.0}})
    assert "casi plano" in estable
    assert "no es exactamente fija" not in estable
    inestable = visor_graficas._nota_cociente(
        {"s": {"mediana": 80.0, "minimo": 60.0, "maximo": 100.0, "primero": 100.0, "ultimo": 60.0}})
    assert "no es exactamente fija" in inestable
    assert "baja un 40 %" in inestable
    assert "casi plano" not in inestable


def test_variantes_1_y_4_con_los_datos_de_sus_experimentos(tmp_path):
    """El visor entiende el esquema real que escriben los experimentos de las Variantes 1 y 4."""
    from aceleracion.variante4_cruces.experimento_graficas import main as experimento_v4
    from auditoria.variante1_ponderada import experimento_ponderada as v1
    import registro_mediciones

    carpeta = tmp_path / "resultados" / "mediciones"
    assert experimento_v4(["--rapido", "--mediciones", str(carpeta), "--salida", str(tmp_path / "svg")]) == 0
    registro_mediciones.guardar(carpeta, "variante1_tiempo.json",
                                {"semilla": 2026, "puntos": v1.medir_series(tamanos=(10, 20), repeticiones=1)})
    razones = v1.datos_razon(cantidad=20)
    registro_mediciones.guardar(carpeta, "variante1_razon.json", {
        "semilla": 2026, "resumen": razones["completas"][1], "resumen_parciales": razones["parciales"][1]})

    partes = visor_graficas.datos(tmp_path)["partes"]
    for clave in ("variante1", "variante4"):
        assert all(g["disponible"] for g in partes[clave]["graficas"].values()), clave
    for clave in ("tiempo_voraz", "tiempo_parciales"):
        assert len(partes["variante1"]["graficas"][clave]["series"]) == 2
    assert razones["completas"][1]["total"]["superan_H_d"] == razones["parciales"][1]["total"]["superan_H_d"] == 0
    assert (tmp_path / "svg" / "figura_v4_mochila_ruta.svg").exists()
