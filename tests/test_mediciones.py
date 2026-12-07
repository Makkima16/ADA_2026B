"""Pruebas del módulo de mediciones, del experimento de la Variante 1 y de su sección en el visor."""

import json
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
sys.path.insert(0, str(RAIZ / "frontend"))

import registro_mediciones as rm                                    # noqa: E402
from auditoria import experimento_graficas_variante1 as v1         # noqa: E402
import visor_graficas                                               # noqa: E402


def test_medir_devuelve_la_mediana_y_cuenta_las_corridas():
    llamadas = []
    t = rm.medir(lambda: llamadas.append(1), repeticiones=5)
    assert len(llamadas) == 5 and t >= 0
    with pytest.raises(ValueError):
        rm.medir(lambda: None, repeticiones=0)


def test_punto_calcula_el_cociente_y_rechaza_teorico_no_positivo():
    p = rm.punto(10, 0.002, 1000, n=10)
    assert p["cociente"] == pytest.approx(2e-6) and p["n"] == 10 and p["tamano"] == 10
    with pytest.raises(ValueError):
        rm.punto(10, 0.1, 0)


def test_guardar_experimento_escribe_formato_comun_e_indice(tmp_path):
    rm.guardar_experimento(tmp_path, "x.json", algoritmo="algo", formula_teorica="n", semilla=7,
                           repeticiones=3, puntos=[rm.punto(1, 0.1, 1), rm.punto(2, 0.2, 2)])
    datos = json.loads((tmp_path / "x.json").read_text(encoding="utf-8"))
    for campo in ("algoritmo", "formula_teorica", "semilla", "repeticiones", "version", "puntos"):
        assert campo in datos
    assert datos["estadistico"] == "mediana"
    assert rm.experimentos(tmp_path) == ["x.json"]
    with pytest.raises(ValueError):
        rm.guardar_experimento(tmp_path, "y.json", algoritmo="a", formula_teorica="n", semilla=1,
                               repeticiones=1, puntos=[{"tamano": 1}])


def test_vaciar_borra_solo_los_json(tmp_path):
    rm.guardar(tmp_path, "a.json", {"x": 1})
    (tmp_path / "nota.txt").write_text("se queda", encoding="utf-8")
    assert rm.vaciar(tmp_path) == 2                      # a.json e indice.json
    assert [p.name for p in tmp_path.iterdir()] == ["nota.txt"]
    assert rm.vaciar(tmp_path / "no_existe") == 0


def test_experimento_v1_rapido_y_visor(tmp_path):
    med = tmp_path / "resultados" / "mediciones"
    assert v1.main(["--rapido", "--mediciones", str(med)]) == 0
    tiempo = json.loads((med / "variante1_tiempo.json").read_text(encoding="utf-8"))
    razon = json.loads((med / "variante1_razon.json").read_text(encoding="utf-8"))
    assert len(tiempo["puntos"]) == 4 * len(v1.RAPIDO_TAMANOS)
    assert {(p["familia"], p["version"]) for p in tiempo["puntos"]} == {
        (f, v) for f in ("aleatoria", "peor") for v in (v1.COMPLETAS, v1.PARCIALES)}
    for p in tiempo["puntos"]:                           # el trabajo teórico es q·r·min(q, r)
        assert p["valor_teorico"] == p["q"] * p["r"] * min(p["q"], p["r"])
    for version in (v1.COMPLETAS, v1.PARCIALES):         # la cota de Chvátal (1979) se cumple
        assert razon["por_version"][version]["total"]["superan_H_d"] == 0
    sec = visor_graficas.datos(tmp_path)["partes"]["variante1"]
    assert sec["disponible"] is True
    assert all(g["disponible"] for g in sec["graficas"].values())
    assert sec["graficas"]["razon"]["series"][-1]["nombre"] == "Cota H(d)"


def test_parciales_son_mas_baratas_y_cubren_menos():
    import random
    rng = random.Random(1)
    S = [{1, 2, 3, 4}, {2, 5}, {6}]
    a = [10, 5, 3]
    for j, sub, costo in v1.generar_parciales(rng, S, a) * 1:
        assert sub < S[j - 1] and 1 <= costo < a[j - 1]
