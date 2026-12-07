"""Lectura de casos que solo traen el presupuesto conjunto (Variante 2)."""

import json

import pytest

from aceleracion.base import lectura as lectura_p1
from aceleracion.variante2_presupuesto.lectura_variante2 import leer_instancia_variante2, trae_datos as trae_v2
from aceleracion.variante2_presupuesto.variante2 import resolver_variante2
from auditoria.base import lectura as lectura_p2
from aceleracion.variante3_paralelo import lectura as lectura_v3


def _caso(tmp_path, parametros):
    datos = {
        "parametros": parametros,
        "flujo": [{"origen": "E01", "destino": "E02"}],
        "categorias_riesgo": [{"id": "R1"}, {"id": "R2"}],
        "etapas": [
            {"id": "E01", "duracion_normal": 10, "costo_aceleracion": 4, "reduccion_tiempo_si_acelera": 5,
             "costo_auditoria": 3, "riesgos_cubiertos_auditoria_completa": ["R1", "R2"],
             "variaciones_auditoria": [{"id": "completa", "costo": 3, "riesgos_cubiertos": ["R1", "R2"]}]},
            {"id": "E02", "duracion_normal": 8, "costo_aceleracion": 2, "reduccion_tiempo_si_acelera": 3,
             "costo_auditoria": 5, "riesgos_cubiertos_auditoria_completa": ["R2"],
             "variaciones_auditoria": [{"id": "completa", "costo": 5, "riesgos_cubiertos": ["R2"]}]},
        ],
    }
    ruta = tmp_path / "conjunto.json"
    ruta.write_text(json.dumps(datos), encoding="utf-8")
    return ruta


CONJUNTO = {"numero_etapas": 2, "numero_categorias_riesgo": 2,
            "presupuesto_conjunto_aceleracion_y_auditoria": 9}


def test_variante2_se_lee_sin_presupuesto_de_la_parte1(tmp_path):
    ruta = _caso(tmp_path, CONJUNTO)
    assert trae_v2(ruta)
    inst = leer_instancia_variante2(ruta)
    assert inst.B_conjunto == 9
    res = resolver_variante2(inst.instancia_p1, inst.opciones_auditoria, inst.B_conjunto)
    assert (res.a_estrella, res.ahorro_exacto, res.duracion_final) == (3, 8, 10)


def test_parte1_y_variante3_no_aplican_pero_parte2_si(tmp_path):
    ruta = _caso(tmp_path, CONJUNTO)
    assert not lectura_p1.trae_datos(ruta)
    assert not lectura_v3.trae_datos(ruta)
    assert lectura_p2.trae_datos(ruta)


def test_con_los_dos_presupuestos_aplican_todas(tmp_path):
    ruta = _caso(tmp_path, dict(CONJUNTO, presupuesto_aceleracion_B=4))
    assert lectura_p1.trae_datos(ruta) and lectura_v3.trae_datos(ruta) and trae_v2(ruta)
    assert leer_instancia_variante2(ruta).instancia_p1.B == 4


def test_sin_ningun_presupuesto_sigue_siendo_error(tmp_path):
    ruta = _caso(tmp_path, {"numero_etapas": 2})
    assert lectura_p1.trae_datos(ruta)
    with pytest.raises(lectura_p1.ErrorDeLectura, match="presupuesto_aceleracion_B"):
        lectura_p1.leer_instancia(ruta)
