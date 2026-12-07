# Evidencias de la entrega (resultados/)

Salida de `python3 run_all.py --casos casos/ data/data-segunda-entrega/g3/ --salida resultados/`. Se regenera completa en
cada corrida; `version.txt` dice con qué commit se generó (todo sale de esa misma versión). Por cada caso, identificado por
su nombre (el caso de la profesora y los cuatro datos de la segunda entrega):

| Archivo | Contenido |
| --- | --- |
| `<caso>_parte1.txt` | Parte 1: etapas aceleradas, costo, ahorro, duración final, tiempo, decisiones de la DP y tabla (si B ≤ 100). Si el flujo del caso no es una cadena, termina con un AVISO (vale la Variante 3) |
| `<caso>_parte1_enfoques.txt` | Las dos tablas de la DP (por presupuesto y por valor): celdas, resultado y tiempo |
| `<caso>_parte2.txt` | Parte 2: traza del voraz paso a paso, cobertura final, óptimo y cota H(d) |
| `<caso>_parte2_enfoques.txt` | Las ocho combinaciones del voraz y su comparación con el voraz base y el óptimo |
| `<caso>_variante1.txt` | Variante 1 (solo completas): traza del voraz ponderado y costo |
| `<caso>_variante1_parcial.txt` | Variante 1 con parciales (extensión) |
| `<caso>_variante2.txt` | Variante 2 (presupuesto conjunto, solo completas): a*, auditoría óptima y del voraz, decisiones de la DP con B − a*, ahorro, duración final, pérdida con el voraz y su cota, tiempo |
| `<caso>_variante2_parcial.txt` | Variante 2 con parciales |
| `<caso>_variante3.txt` | Variante 3 (DAG): ruta crítica inicial, exacto (si n ≤ 20) y heurística con su comprobación, brecha y traza paso a paso de la heurística |
| `resumen.csv`, `comparacion.md`, `resumen_enfoques.json` | Resumen por caso y parte (las partes que un caso no trae figuran como «no aplica»), tablas comparativas y los mismos datos en JSON |
| `version.txt` | Commit, fecha, versión de Python, comando, número de casos y si se corrieron las mediciones |
| `mediciones/` | Un JSON por experimento de las gráficas (con `indice.json`, semilla y versión del código); lo dibuja el visor en `/graficas` |

Los tiempos de los casos son de una sola ejecución y dependen de la máquina; los de `mediciones/` son la mediana de 7 corridas.
