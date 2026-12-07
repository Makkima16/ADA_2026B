# Evidencias de la entrega (resultados/)

Se regenera con estos dos comandos, desde la raíz; `version.txt` dice con qué commit se generó:

```
python3 run_all.py --casos casos/ --salida resultados/ --mediciones
python3 run_all.py --casos data/data-segunda-entrega/g3 --salida resultados/segunda_entrega
```

La raíz tiene los casos de `casos/`; `segunda_entrega/`, los datos de prueba del grupo 3; `mediciones/`, los tiempos y
comparaciones que dibuja el visor (cada JSON guarda el commit con el que se midió; se vuelven a medir solo si cambia
un algoritmo). Las evidencias de los casos simulados de las Variantes 3 y 4 están en
`pruebas/resultados_propios/variante3/` y `variante4/`. Por cada caso, identificado por su nombre:

| Archivo | Contenido |
| --- | --- |
| `<caso>_parte1.txt` | Parte 1: etapas aceleradas, costo, ahorro, duración final, tiempo, decisiones de la DP y tabla (si B ≤ 100) |
| `<caso>_parte1_enfoques.txt` | Las dos tablas de la DP (por presupuesto y por valor): celdas, resultado y tiempo |
| `<caso>_parte2.txt` | Parte 2: traza del voraz paso a paso, cobertura final, óptimo y cota H(d) |
| `<caso>_parte2_enfoques.txt` | Las ocho combinaciones del voraz y su comparación con el voraz base y el óptimo |
| `<caso>_variante1.txt` | Variante 1 (solo completas): traza del voraz ponderado y costo |
| `<caso>_variante1_parcial.txt` | Variante 1 con parciales (extensión) |
| `<caso>_variante2.txt`, `<caso>_variante2_parcial.txt` | Variante 2: a*, etapas aceleradas, pérdida frente al voraz y tabla de la DP |
| `<caso>_variante3.txt` | Variante 3: exacto, heurística y su traza |
| `<caso>_variante4.txt` | Variante 4: lo anterior, la mochila sobre una sola ruta y la tabla de rutas |
| `resumen.csv`, `comparacion.md`, `resumen_enfoques.json` | Resumen por caso y por enfoque, tablas comparativas y los mismos datos en JSON |
| `version.txt` | Commit, fecha, versión de Python, comando y número de casos |
| `resultados_<parte>_<fecha>.txt` | La respuesta final de cada caso y su tiempo, por parte o variante |
| `log_<parte>_<fecha>.txt` | Versión, comando, archivos leídos y el paso a paso de cada caso |
| `resultados_y_logs_<fecha>.zip` | Los archivos anteriores en las carpetas `resultados/` y `logs/` |

Los tiempos son de una sola ejecución y dependen de la máquina.
