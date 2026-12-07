"""Pruebas del reconocimiento del tipo de caso (frontend/estatico/tipo_caso.js).

Comprueba que el estático se sirve y está en TIPOS_ESTATICOS del servidor, y —si hay `node`
instalado— que la función de detección reconoce los archivos de data/data-segunda-entrega/g3:
variante_2 usa solo el presupuesto conjunto, variante_3 y variante_4 no son una cadena y
variante_1 es la ponderada por costos."""

import json
import shutil
import subprocess
import sys
import threading
import urllib.request
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
FRONTEND = RAIZ / "frontend"
ESTATICO = FRONTEND / "estatico"
DATOS = RAIZ / "data" / "data-segunda-entrega" / "g3"

sys.path.insert(0, str(FRONTEND))
import servidor  # noqa: E402


def _node():
    """Ruta de `node`, o None si no está instalado."""
    return shutil.which("node")


def test_tipo_caso_js_registrado_y_servido():
    """El estático existe, está en TIPOS_ESTATICOS y el servidor lo sirve con su tipo MIME."""
    assert (ESTATICO / "tipo_caso.js").is_file()
    assert "tipo_caso.js" in servidor.TIPOS_ESTATICOS
    assert servidor.TIPOS_ESTATICOS["tipo_caso.js"].startswith("application/javascript")
    visor = servidor.ThreadingHTTPServer(("127.0.0.1", 0), servidor.Visor)
    hilo = threading.Thread(target=visor.serve_forever, daemon=True)
    hilo.start()
    try:
        url = "http://127.0.0.1:%d/estatico/tipo_caso.js" % visor.server_address[1]
        with urllib.request.urlopen(url, timeout=10) as respuesta:
            cuerpo = respuesta.read()
            assert respuesta.status == 200
            assert b"detectar" in cuerpo
    finally:
        visor.shutdown()
        visor.server_close()


@pytest.mark.skipif(_node() is None or not DATOS.is_dir(),
                    reason="falta node o los datos de la segunda entrega")
def test_detectar_con_los_casos_de_la_segunda_entrega(tmp_path):
    """La detección reconoce cada archivo: V2 solo conjunto; V3 y V4 no son cadena; V1 ponderada."""
    script = (
        "const api = require(process.argv[2]);\n"
        "const fs = require('fs');\n"
        "const fuera = {};\n"
        "for (const camino of process.argv.slice(3)) {\n"
        "  const d = api.detectar(fs.readFileSync(camino, 'utf8'));\n"
        "  fuera[camino] = { conjunto: d.conjunto, aceleracion: d.aceleracion,"
        " flujoNoCadena: d.flujoNoCadena, ponderada: d.ponderada };\n"
        "}\n"
        "console.log(JSON.stringify(fuera));\n"
    )
    camino_script = tmp_path / "probar_tipo_caso.js"
    camino_script.write_text(script, encoding="utf-8")
    archivos = [str(DATOS / nombre) for nombre in
                ("variante_1.json", "variante_2.json", "variante_3.json", "variante_4.json")]
    for camino in archivos:
        assert Path(camino).is_file(), "falta %s" % camino
    proceso = subprocess.run(
        [_node(), str(camino_script), str(ESTATICO / "tipo_caso.js")] + archivos,
        capture_output=True, text=True, timeout=60, check=True)
    resultado = {nombre: json.loads(proceso.stdout)[str(DATOS / nombre)] for nombre in
                 ("variante_1.json", "variante_2.json", "variante_3.json", "variante_4.json")}
    # variante_1: ponderada por costos, cadena, sin presupuesto conjunto.
    assert resultado["variante_1.json"] == {"conjunto": False, "aceleracion": True,
                                            "flujoNoCadena": False, "ponderada": True}
    # variante_2: solo el presupuesto conjunto (no trae presupuesto_aceleracion_B).
    assert resultado["variante_2.json"] == {"conjunto": True, "aceleracion": False,
                                            "flujoNoCadena": False, "ponderada": False}
    # variante_3 y variante_4: etapas en paralelo (el flujo no es una cadena).
    for nombre in ("variante_3.json", "variante_4.json"):
        assert resultado[nombre] == {"conjunto": False, "aceleracion": True,
                                     "flujoNoCadena": True, "ponderada": False}


@pytest.mark.skipif(_node() is None, reason="falta node")
def test_detectar_no_avisa_si_no_es_json(tmp_path):
    """Un texto que no es JSON devuelve null: la detección no avisa nada."""
    camino = tmp_path / "caso_txt.txt"
    camino.write_text("6 3\n1 2\n2 3\n1 3\n", encoding="utf-8")
    script = (
        "const api = require(process.argv[2]);\n"
        "const fs = require('fs');\n"
        "console.log(JSON.stringify([\n"
        "  api.detectar(''),\n"
        "  api.detectar('hola, esto no es JSON'),\n"
        "  api.detectar(fs.readFileSync(process.argv[3], 'utf8')),\n"
        "]));\n"
    )
    camino_script = tmp_path / "probar_no_json.js"
    camino_script.write_text(script, encoding="utf-8")
    proceso = subprocess.run([_node(), str(camino_script), str(ESTATICO / "tipo_caso.js"), str(camino)],
                             capture_output=True, text=True, timeout=60, check=True)
    assert json.loads(proceso.stdout) == [None, None, None]
