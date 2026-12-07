"""La página /resultados del visor muestra lo que run_all.py dejó escrito."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "frontend"))

import run_all  # noqa: E402
import servidor  # noqa: E402


def test_estado_y_trazas_de_una_corrida(tmp_path, monkeypatch):
    casos, salida = tmp_path / "casos", tmp_path / "r"
    casos.mkdir()
    (casos / "c1.txt").write_text("3\n1 2\n3\n", encoding="utf-8")
    run_all.main(["--casos", str(casos), "--salida", str(salida), "--sin-tabla"])
    monkeypatch.setattr(servidor, "CARPETA_RESULTADOS", salida)

    estado = servidor.estado_resultados()
    assert {fila["caso"] for fila in estado["resumen"]} == {"c1"}
    assert "Commit:" in estado["version"]
    traza = next(fila["traza"] for fila in estado["resumen"] if fila["traza"])
    assert servidor.probar_casos.leer_traza(traza, salida)
    assert "/resultados" in servidor.PAGINAS
