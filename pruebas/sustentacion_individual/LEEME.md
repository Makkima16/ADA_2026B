# Sustentación individual — Laura (G3, Ruta, auditoría ponderada)

Lo que cambié es cómo el voraz ponderado elige la siguiente interacción
(`voraz_ponderado` en `src/auditoria/variante1_ponderada/ponderada.py`).
La regla se escoge con la variable `REGLA_PONDERADA`; si no se pone, corre el voraz normal.

El dato es el mismo de la grupal: `entrada/caso_sustentacion_grupal.json` (50 interacciones, 35 categorías).

| Regla | Qué hace | Resultado | Costo |
|---|---|---|---|
| sin regla | el voraz de siempre (menor costo por categoría nueva) | E26, E22, E30, E29, E02, E10, E33, E09, E34, E43 | 62 |
| 1 | saca una y mete otra si sigue cubriendo y sale más barato (sacó E29 y metió E24) | E26, E22, E30, E02, E10, E33, E09, E34, E43, E24 | 60 |
| 2 | en cada paso guarda las dos mejores y arma dos coberturas (61 y 62), se queda con la más barata | E26, E22, E29, E02, E10, E33, E09, E34, E45 | 61 |
| 3 | parte en dos mitades (E01–E25 y E26–E50) y corre el voraz en cada una (76 y 66) | E26, E29, E30, E32, E34, E33, E43, E35 | 66 |

La salida de cada una está en `regla0/`, `regla1/`, `regla2/` y `regla3/` (la traza es `caso_sustentacion_grupal_variante1.txt`).

Para correrlas (PowerShell), cambiando el número:

```
$env:REGLA_PONDERADA="1"; python run_all.py --casos pruebas/sustentacion_individual/entrada --salida pruebas/sustentacion_individual/regla1 --partes variante
```

Pruebas: `python -m pytest tests/test_reglas_sustentacion.py`
