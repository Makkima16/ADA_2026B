"""Pruebas del visor local: análisis de la Variante 2 (presupuesto conjunto, página /conjunto)."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "frontend"))
import visor_conjunto  # noqa: E402


def _caso(costos, B):
    """Caso pequeño de la Variante 2 en el formato de la profesora: 2 etapas y 2 categorías de riesgo."""
    datos = [
        (10, 2, 3, costos[0], ["R1"]),
        (8, 2, 2, costos[1], ["R2"]),
    ]
    etapas = []
    for k, (t, c, d, a, riesgos) in enumerate(datos, start=1):
        etapas.append({
            "id": "E%02d" % k,
            "duracion_normal": t,
            "costo_aceleracion": c,
            "reduccion_tiempo_si_acelera": d,
            "riesgos_cubiertos_auditoria_completa": riesgos,
            "variaciones_auditoria": [{"id": "completa", "costo": a, "riesgos_cubiertos": riesgos}],
        })
    return json.dumps({
        "caso": "conjunto",
        "parametros": {"presupuesto_conjunto_aceleracion_y_auditoria": B},
        "flujo": [{"origen": "E01", "destino": "E02"}],
        "categorias_riesgo": [{"id": "R1", "categoria": "r1"}, {"id": "R2", "categoria": "r2"}],
        "etapas": etapas,
    }, ensure_ascii=False)


def _analizar(tmp_path, texto, nombre="caso_v2"):
    camino = tmp_path / ("%s.json" % nombre)
    camino.write_text(texto, encoding="utf-8")
    return visor_conjunto.analizar(camino.read_text(encoding="utf-8"), nombre)


def test_caso_pequeno_con_solucion(tmp_path):
    """a* = 7 (hay que auditar las dos); sobran 3 y la DP acelera solo E01 (c=2, d=3)."""
    datos = _analizar(tmp_path, _caso([3, 4], B=10))
    assert datos["hay_solucion"] is True
    assert datos["version"] == "única"
    assert datos["a_estrella"] == 7
    assert datos["B_restante"] == 3
    assert datos["aceleradas"] == [1]
    assert datos["costo_aceleracion"] == 2
    assert datos["ahorro"] == 3
    assert (datos["duracion_original"], datos["duracion_final"]) == (18, 15)
    assert datos["J_optimo"] == [1, 2]
    assert datos["opciones"][0]["etiqueta"] == "E01"
    # El voraz ponderado también elige las dos y no pierde ahorro (en este caso).
    assert datos["hay_solucion_voraz"] is True
    assert datos["costo_voraz"] == 7
    assert datos["perdida_real"] == 0
    assert datos["perdida_real"] <= datos["perdida_maxima"]
    # Paso a paso y tabla pequeña presentes.
    assert datos["decisiones"][0]["b"] == 3
    assert datos["tabla_dp"] is not None and len(datos["tabla_dp"]) == 3
    assert "Variante 2" in datos["evidencia"]


def test_caso_pequeno_sin_solucion(tmp_path):
    """a* = 17 > B = 10: no hay solución y el motivo lo dice."""
    datos = _analizar(tmp_path, _caso([8, 9], B=10))
    assert datos["hay_solucion"] is False
    assert datos["a_estrella"] == 17
    assert "supera" in datos["motivo_sin_solucion"]
    assert "no hay solución" in datos["motivo_sin_solucion"].lower()
    assert datos["decisiones"] is None
    assert datos["tabla_dp"] is None
    assert "no hay solución" in datos["evidencia"].lower()


def test_caso_que_no_es_de_la_variante(tmp_path):
    """Sin el campo del presupuesto conjunto, el análisis avisa con ValueError."""
    texto = json.dumps({"parametros": {"presupuesto_aceleracion_B": 5}, "etapas": []})
    with pytest.raises(ValueError):
        _analizar(tmp_path, texto, nombre="otro_caso")
