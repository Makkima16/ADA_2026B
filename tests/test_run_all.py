"""Prueba de punta a punta de run_all.py en una carpeta temporal.  [Integrante 3]"""

import csv
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest

import run_all  # noqa: E402


def _preparar(tmp_path):
    casos = tmp_path / "casos"
    casos.mkdir()
    datos = {
        "parametros": {"numero_etapas": 3, "numero_categorias_riesgo": 6, "presupuesto_aceleracion_B": 5},
        "categorias_riesgo": [{"id": "R%02d" % c, "categoria": "c%d" % c} for c in range(1, 7)],
        "etapas": [
            {"id": "E01", "duracion_normal": 6, "costo_aceleracion": 2, "reduccion_tiempo_si_acelera": 3,
             "riesgos_cubiertos_auditoria_completa": ["R01", "R02", "R03"], "costo_auditoria": 6},
            {"id": "E02", "duracion_normal": 5, "costo_aceleracion": 3, "reduccion_tiempo_si_acelera": 4,
             "riesgos_cubiertos_auditoria_completa": ["R04", "R05", "R06"], "costo_auditoria": 6},
            {"id": "E03", "duracion_normal": 5, "costo_aceleracion": 4, "reduccion_tiempo_si_acelera": 5,
             "riesgos_cubiertos_auditoria_completa": ["R01", "R02", "R04", "R05"], "costo_auditoria": 4},
        ],
    }
    (casos / "a_json.json").write_text(json.dumps(datos), encoding="utf-8")
    (casos / "b_sin_costos.txt").write_text("6 3\n1 2 4 5\n1 2 3\n4 5 6\n", encoding="utf-8")
    (casos / "c_roto.txt").write_text("3 2\n1 9\n1 2 3\n", encoding="utf-8")
    return casos, tmp_path / "resultados"


def test_run_all_genera_todo(tmp_path):
    casos, salida = _preparar(tmp_path)
    antes = sorted(p.name for p in casos.iterdir())
    codigo = run_all.main(["--casos", str(casos), "--salida", str(salida)])

    assert sorted(p.name for p in casos.iterdir()) == antes            # casos/ no se toca
    for nombre in ("a_json_parte1.txt", "a_json_parte2.txt", "a_json_variante1.txt",
                   "b_sin_costos_parte2.txt", "b_sin_costos_variante1.txt", "resumen.csv", "version.txt"):
        assert (salida / nombre).exists(), nombre
    assert not (salida / "b_sin_costos_parte1.txt").exists()             # un .txt no tiene Parte 1

    filas = {(f["caso"], f["parte"]): f for f in csv.DictReader(open(salida / "resumen.csv", encoding="utf-8"))}
    assert filas[("a_json", "parte1")]["resultado"].startswith("A=[1, 2]")
    assert filas[("a_json", "variante1")]["resultado"].startswith("J=[3, 1, 2] costo=16")
    assert filas[("a_json", "variante1")]["tiempo_s"] != ""
    assert "no se ejecuta" in filas[("b_sin_costos", "variante1")]["resultado"]
    assert filas[("c_roto", "parte2")]["resultado"].startswith("ERROR")    # el error no detiene a los demás
    assert codigo == 1                                                    # hubo un caso con error
    assert "Paso 1: interacción 3 (E03)" in (salida / "a_json_variante1.txt").read_text(encoding="utf-8")


def test_run_all_regenera_y_no_borra_ajenos(tmp_path):
    casos, salida = _preparar(tmp_path)
    salida.mkdir()
    (salida / "viejo_parte2.txt").write_text("evidencia vieja", encoding="utf-8")
    (salida / "notas.md").write_text("no es de run_all", encoding="utf-8")
    run_all.main(["--casos", str(casos), "--salida", str(salida)])
    assert not (salida / "viejo_parte2.txt").exists()                    # lo generado antes se regenera
    assert (salida / "notas.md").exists()                                # lo ajeno no se borra


# ------------------------------------------------------------------ Variantes 2, 3 y 4

RAIZ = Path(__file__).resolve().parents[1]
G3 = RAIZ / "data" / "data-segunda-entrega" / "g3"


def _correr(tmp_path, casos, *opciones):
    salida = tmp_path / "resultados"
    assert run_all.main(["--casos", str(casos), "--salida", str(salida), "--sin-tabla", *opciones]) == 0
    with open(salida / "resumen.csv", encoding="utf-8") as f:
        return salida, {(x["caso"], x["parte"]): x for x in csv.DictReader(f)}


def test_variantes_2_3_y_4_con_los_datos_de_la_segunda_entrega(tmp_path):
    salida, filas = _correr(tmp_path, G3)
    assert filas[("variante_2", "variante2")]["resultado"].startswith("a*=7")
    assert "pérdida: 4" in filas[("variante_2", "variante2")]["resultado"]
    assert "duración 69 -> 48" in filas[("variante_3", "variante3")]["resultado"]
    assert "duración 75 -> 49" in filas[("variante_4", "variante4")]["resultado"]
    assert ("variante_4", "variante3") not in filas and ("variante_3", "variante4") not in filas
    for archivo in ("variante_2_variante2.txt", "variante_3_variante3.txt", "variante_4_variante4.txt"):
        assert (salida / archivo).read_text(encoding="utf-8").startswith("Versión del código:")
    # Parte 1 advierte los flujos que no son cadena, y solo esos.
    assert "no es una cadena" in filas[("variante_3", "parte1")]["resultado"]
    assert "AVISO" in (salida / "variante_4_parte1.txt").read_text(encoding="utf-8")
    assert "no es una cadena" not in filas[("variante_1", "parte1")]["resultado"]
    comparacion = (salida / "comparacion.md").read_text(encoding="utf-8")
    for titulo in ("## Variante 2", "## Variante 3", "## Variante 4"):
        assert titulo in comparacion


def test_pedir_solo_la_variante_4_la_corre_aunque_el_caso_no_la_declare(tmp_path):
    casos = tmp_path / "casos"
    casos.mkdir()
    (casos / "sin_etiqueta.json").write_text((G3 / "variante_3.json").read_text(encoding="utf-8")
                                              .replace("paralelo_sin_cruce", "otra_cosa"), encoding="utf-8")
    salida, filas = _correr(tmp_path, casos, "--partes", "variante4")
    assert set(filas) == {("sin_etiqueta", "variante4")}
    assert (salida / "sin_etiqueta_variante4.txt").exists()


def test_caso_simulado_sin_cruce(tmp_path):
    salida, filas = _correr(tmp_path, RAIZ / "pruebas" / "casos_propios" / "variante3")
    resultado = filas[("simulado_sin_cruce", "variante3")]["resultado"]
    assert "óptimo A=[3] duración 45 -> 37" in resultado
    assert "heurística A=[2] duración 42 (brecha 5)" in resultado
    # Con la arista B -> C una ruta pasa por todas las etapas: debe coincidir con la mochila de la Parte 1.
    assert "duración 45 -> 37" in filas[("simulado_sin_cruce", "parte1")]["resultado"]
    assert "no es una cadena" not in filas[("simulado_sin_cruce", "parte1")]["resultado"]


def test_caso_simulado_con_cruces(tmp_path):
    _, filas = _correr(tmp_path, RAIZ / "pruebas" / "casos_propios" / "variante4")
    assert "promete 12, el flujo dura 30" in filas[("simulado_cruces", "variante4")]["resultado"]


def test_mediciones_vacia_la_carpeta_y_corre_cada_experimento(tmp_path, monkeypatch):
    falso = tmp_path / "experimento_falso.py"
    falso.write_text("import sys, pathlib\n(pathlib.Path(sys.argv[2]) / 'nuevo.json').write_text('{}')\n",
                     encoding="utf-8")
    monkeypatch.setattr(run_all, "EXPERIMENTOS", (str(falso),))
    salida = tmp_path / "resultados"
    (salida / "mediciones").mkdir(parents=True)
    (salida / "mediciones" / "viejo.json").write_text("{}", encoding="utf-8")
    _correr(tmp_path, RAIZ / "pruebas" / "casos_propios" / "variante3", "--mediciones")
    assert [p.name for p in (salida / "mediciones").iterdir()] == ["nuevo.json"]


def test_varias_carpetas_de_casos(tmp_path, monkeypatch):
    abiertos = []
    monkeypatch.setattr(run_all, "abrir_visor", lambda *args: abiertos.append(args))
    una, otra = tmp_path / "a", tmp_path / "b"
    una.mkdir()
    otra.mkdir()
    (una / "c1.txt").write_text("3\n1 2\n3\n", encoding="utf-8")
    (otra / "c2.txt").write_text("3\n1 2\n3\n", encoding="utf-8")
    salida = tmp_path / "r"
    run_all.main(["--casos", str(una), str(otra), "--salida", str(salida), "--sin-tabla"])
    resumen = (salida / "resumen.csv").read_text(encoding="utf-8")
    assert "c1," in resumen and "c2," in resumen
    assert abiertos == []                       # llamado desde código: no abre el visor

    (otra / "c1.txt").write_text("3\n1 2\n3\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="mismo nombre"):
        run_all.main(["--casos", str(una), str(otra), "--salida", str(salida), "--sin-tabla"])
