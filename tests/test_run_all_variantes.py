"""run_all.py con las Variantes 2 y 3, varias carpetas de casos y las mediciones.  [Integrante 3]"""

import csv
import json
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
import run_all  # noqa: E402

DATA = RAIZ / "data" / "data-segunda-entrega" / "g3"
CASO = RAIZ / "casos" / "entrada_G3_mochila_20_nodos.json"


def _filas(salida):
    with open(salida / "resumen.csv", encoding="utf-8") as f:
        return {(r["caso"], r["parte"]): r for r in csv.DictReader(f)}


def test_variantes_2_y_3_con_dos_carpetas(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir(), b.mkdir()
    shutil.copy(CASO, a)
    for nombre in ("variante_2.json", "variante_4.json"):
        shutil.copy(DATA / nombre, b)
    salida = tmp_path / "salida"
    assert run_all.main(["--sin-mediciones", "--sin-tabla", "--casos", str(a), str(b), "--salida", str(salida)]) == 0
    filas = _filas(salida)
    # caso de la profesora: la V3 exacta en la cadena da lo mismo que la Parte 1 (ahorro 55, duración 446)
    assert "501 -> 446" in filas[("entrada_G3_mochila_20_nodos", "parte1")]["resultado"]
    assert "501 -> 446" in filas[("entrada_G3_mochila_20_nodos", "variante3")]["resultado"]
    assert filas[("entrada_G3_mochila_20_nodos", "variante2")]["resultado"].startswith("a*=26 ")
    assert filas[("entrada_G3_mochila_20_nodos", "variante2_parcial")]["resultado"].startswith("a*=24 ")
    # caso solo de la V2: Parte 1 y V3 no aplican; el voraz cuesta más que a*
    assert filas[("variante_2", "parte1")]["resultado"].startswith("no aplica")
    assert filas[("variante_2", "variante3")]["resultado"].startswith("no aplica")
    assert "a*=7 voraz=10" in filas[("variante_2", "variante2")]["resultado"]
    # DAG con cruces: la Parte 1 avisa que no es una cadena y la V3 da el exacto y la heurística
    assert "no es una cadena" in filas[("variante_4", "parte1")]["resultado"]
    assert "75 -> 49" in filas[("variante_4", "variante3")]["resultado"]
    assert (salida / "variante_4_variante3.txt").read_text(encoding="utf-8").count("Paso ") >= 1
    md = (salida / "comparacion.md").read_text(encoding="utf-8")
    assert "## Variante 2" in md and "## Variante 3" in md
    resumen = json.loads((salida / "resumen_enfoques.json").read_text(encoding="utf-8"))
    assert {f["caso"] for f in resumen["variante3"]} == {"entrada_G3_mochila_20_nodos", "variante_4"}


def test_nombres_repetidos_entre_carpetas_es_error(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir(), b.mkdir()
    shutil.copy(CASO, a)
    shutil.copy(CASO, b)
    try:
        run_all.main(["--sin-mediciones", "--casos", str(a), str(b), "--salida", str(tmp_path / "s")])
    except SystemExit as e:
        assert "mismo nombre" in str(e)
    else:
        raise AssertionError("debió fallar")


def test_mediciones_rapidas_vacian_y_reescriben(tmp_path):
    casos = tmp_path / "casos"
    casos.mkdir()
    shutil.copy(DATA / "variante_2.json", casos)
    salida = tmp_path / "salida"
    (salida / "mediciones").mkdir(parents=True)
    (salida / "mediciones" / "viejo.json").write_text("{}", encoding="utf-8")
    assert run_all.main(["--mediciones-rapidas", "--sin-tabla", "--partes", "variante2",
                         "--casos", str(casos), "--salida", str(salida)]) == 0
    med = salida / "mediciones"
    assert not (med / "viejo.json").exists()
    indice = json.loads((med / "indice.json").read_text(encoding="utf-8"))["experimentos"]
    for nombre in ("parte1_tiempo_vs_n.json", "parte2_tiempo.json", "variante1_tiempo.json",
                   "variante1_razon.json", "variante2_perdida_vs_B.json", "v3_exacto.json"):
        assert nombre in indice
    for nombre in indice:
        assert "version" in json.loads((med / nombre).read_text(encoding="utf-8"))
    assert "rápidas" in (salida / "version.txt").read_text(encoding="utf-8")


def test_experimento_que_termina_con_error_no_detiene_los_demas(tmp_path, monkeypatch):
    """Un experimento que llama a sys.exit (p. ej. argparse con una opción desconocida) queda como error y se sigue."""
    import types
    falso = types.ModuleType("experimento_falso")

    def main(argv):
        raise SystemExit(2)
    falso.main = main
    monkeypatch.setitem(sys.modules, "experimento_falso", falso)
    monkeypatch.setattr(run_all, "EXPERIMENTOS", (("Falso", "experimento_falso", [], False),
                                                  ("Variante 1", "auditoria.experimento_graficas_variante1", ["--rapido"], False)))
    resultados = run_all.correr_mediciones(tmp_path / "med", rapidas=True)
    assert resultados[0] == ("Falso", "ERROR: terminó con código 2")
    assert resultados[1] == ("Variante 1", 0)


def test_avisa_archivos_viejos_antes_de_correr(tmp_path, monkeypatch):
    assert run_all.archivos_faltantes() == []
    monkeypatch.setattr(run_all, "ARCHIVOS_INTEGRANTE_3", (("src/registro_mediciones.py", "texto que no está"),
                                                           ("no/existe.py", "x")))
    faltan = run_all.archivos_faltantes()
    assert "versión vieja" in faltan[0] and "no existe" in faltan[1]
    try:
        run_all.main(["--sin-mediciones", "--casos", str(RAIZ / "casos"), "--salida", str(tmp_path / "s")])
    except SystemExit as e:
        assert "src/registro_mediciones.py" in str(e)
    else:
        raise AssertionError("debió avisar")
    assert not (tmp_path / "s").exists()          # no corrió nada
