"""Resultados, logs y zip que se entregan de una ejecución (terminal y visor)."""

import os
import sys
import zipfile

RAIZ = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "src"))

import pytest  # noqa: E402

import run_all  # noqa: E402
from generacion_casos.probar import conservar_zip, guardar_ejecucion, listar_registros  # noqa: E402

CASO_TXT = "3\n1 2\n3\n"
CASO_DOCENTE = os.path.join(RAIZ, "casos", "entrada_G3_mochila_20_nodos.json")


def _correr(tmp_path, *opciones):
    casos, salida = tmp_path / "casos", tmp_path / "r"
    casos.mkdir(exist_ok=True)
    with open(CASO_DOCENTE, encoding="utf-8") as f:
        (casos / "docente.json").write_text(f.read(), encoding="utf-8")
    assert run_all.main(["--casos", str(casos), "--salida", str(salida), "--sin-tabla", *opciones]) == 0
    return salida


@pytest.mark.parametrize("opcion, parte", [("parte1", "parte1"), ("parte2", "parte2"), ("variante", "variante1"),
                                           ("variante2", "variante2"), ("variante3", "variante3"),
                                           ("variante4", "variante4")])
def test_una_parte_genera_sus_dos_archivos_sin_zip(tmp_path, capsys, opcion, parte):
    salida = _correr(tmp_path, "--partes", opcion)
    nombres = listar_registros(salida)
    assert len(nombres) == 2
    assert nombres[0].startswith("log_%s_" % parte) and nombres[1].startswith("resultados_%s_" % parte)
    log = (salida / nombres[0]).read_text(encoding="utf-8")
    assert "Comando: python3 run_all.py" in log and "Detalle del paso a paso" in log
    assert "Resultado:" in (salida / nombres[1]).read_text(encoding="utf-8")
    impreso = capsys.readouterr().out
    assert str(salida) in impreso and all(n in impreso for n in nombres)


def test_todo_genera_un_zip_y_se_regenera_sin_acumular(tmp_path):
    _correr(tmp_path)
    salida = _correr(tmp_path)
    nombres = listar_registros(salida)
    zips = [n for n in nombres if n.endswith(".zip")]
    assert len(zips) == 1
    with zipfile.ZipFile(salida / zips[0]) as z:
        dentro = z.namelist()
    assert sorted(os.path.basename(n) for n in dentro) == sorted(n for n in nombres if n.endswith(".txt"))
    assert {n.split("/")[0] for n in dentro} == {"resultados", "logs"}
    for parte in ("parte1", "parte2", "variante1", "variante2", "variante3"):
        assert sum("_%s_" % parte in n for n in dentro) == 2


def test_guardar_desde_el_visor(tmp_path):
    carpeta, archivos = guardar_ejecucion("parte2", CASO_TXT, "mi caso", tmp_path)
    assert carpeta.parent == tmp_path and (carpeta / "entrada" / "mi_caso.txt").is_file()
    assert len(archivos) == 2 and all((carpeta / n).is_file() for n in archivos)
    otra, _ = guardar_ejecucion("parte2", CASO_TXT, "mi caso", tmp_path)
    assert otra != carpeta                      # una ejecución no pisa a la anterior
    with pytest.raises(ValueError):
        guardar_ejecucion("parte9", CASO_TXT, "x", tmp_path)


def test_el_zip_de_aleatorios_se_conserva(tmp_path):
    salida, destino = _correr(tmp_path), tmp_path / "ejecuciones"
    copia = conservar_zip(salida, destino)
    assert os.path.isfile(copia) and zipfile.is_zipfile(copia)
    assert conservar_zip(salida, destino) == copia and len(list(destino.iterdir())) == 1
    vacia = tmp_path / "vacia"
    vacia.mkdir()
    assert conservar_zip(vacia, destino) == ""
