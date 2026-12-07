# Comparación de resultados

Versión del código: 57f6aef · Generado: 2026-12-06 23:22:28 · Casos: 20

El mínimo real (óptimo) de la Parte 2 y de la variante se calcula por fuerza bruta con n ≤ 12 y, si no, por subconjuntos de categorías con r ≤ 16; en la Parte 1 solo por fuerza bruta con n ≤ 12. Donde no se puede calcular aparece «—».

No aplica la Parte 1 en 20 casos (no traen sus datos; se analizan solo con la otra parte): 01_no_factible, 02_todos_optimos, 03_clasico_no_optimo, 04_solo_esenciales, 05_solo_parejas, 06_solo_todo, 07_ninguno_acierta, 08_esenciales_empeora ….

## Resumen

- **Parte 2:** el voraz fue óptimo en 5 de 15 casos con mínimo real; razón máxima 2.000; casos que superan H(d): 0.


### Parte 2 — los ocho enfoques del voraz

- **19 casos factibles**, 15 con mínimo real (fuerza bruta con n ≤ 12; si no, subconjuntos de categorías con r ≤ 16). Comprobación independiente de la cobertura: 0 de 152 ejecuciones no cubrieron todas las categorías (debe ser 0).

«No llegó al mínimo» cuenta los casos con óptimo en que el enfoque usó más interacciones que el mínimo. «Contra el voraz base» cuenta en cuántos casos usó menos (mejor), igual o más (peor).

| Enfoque | No llegó al mínimo | Contra el voraz base (mejor / igual / peor) | Razón máxima al óptimo | Pasó de H(d) | Tiempo medio (ms) |
| --- | :---: | :---: | ---: | ---: | ---: |
| Voraz base | 10 de 15 | — (es la referencia) | 2.000 | 0 | 0.034 |
| Esenciales | 9 de 15 | 6 / 11 / 2 | 2.000 | 0 | 0.038 |
| Rareza | 7 de 15 | 6 / 12 / 1 | 2.000 | 0 | 0.112 |
| Parejas | 6 de 15 | 7 / 9 / 3 | 1.333 | 0 | 0.152 |
| Esenciales + rareza | 6 de 15 | 8 / 9 / 2 | 2.000 | 0 | 0.074 |
| Esenciales + parejas | 3 de 15 | 11 / 6 / 2 | 1.333 | 0 | 0.106 |
| Rareza + parejas | 1 de 15 | 12 / 6 / 1 | 1.333 | 0 | 0.559 |
| Los tres (enfoque D) | 1 de 15 | 12 / 6 / 1 | 1.333 | 0 | 0.403 |

No llegó al mínimo, según la densidad (casos con óptimo de cada una):

| Enfoque | ralo (9 casos) | medio (4 casos) | denso (6 casos) |
| --- | :---: | :---: | :---: |
| Voraz base | 3 | 3 | 4 |
| Esenciales | 3 | 4 | 2 |
| Rareza | 1 | 2 | 4 |
| Parejas | 2 | 2 | 2 |
| Esenciales + rareza | 2 | 2 | 2 |
| Esenciales + parejas | 2 | 1 | 0 |
| Rareza + parejas | 1 | 0 | 0 |
| Los tres (enfoque D) | 1 | 0 | 0 |



## Detalle por caso

## Parte 2 (mínimo número) vs Variante 1 (mínimo costo)

«Costo del J de la Parte 2» = lo que costaría auditar, con los costos a_j, las interacciones que elige el voraz de la Parte 2. «Ahorro» = cuánto más barato sale el voraz ponderado.

| Caso | n | r | d | H(d) | P2: \|J\| | P2: óptimo | P2: razón | V1: \|J\| | V1: costo | V1: óptimo | V1: razón | Costo del J de la P2 | Ahorro de la V1 | P2 (ms) | V1 (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 02_todos_optimos | 3 | 4 | 2 | 1.500 | 2 | 2 | 1.000 | — | — | — | — | — | sin costos | 0.022 | — |
| 03_clasico_no_optimo | 3 | 6 | 4 | 2.083 | 3 | 2 | 1.500 | — | — | — | — | — | sin costos | 0.010 | — |
| 04_solo_esenciales | 4 | 6 | 3 | 1.833 | 4 | 3 | 1.333 | — | — | — | — | — | sin costos | 0.010 | — |
| 05_solo_parejas | 5 | 14 | 8 | 2.718 | 3 | 2 | 1.500 | — | — | — | — | — | sin costos | 0.011 | — |
| 06_solo_todo | 7 | 7 | 3 | 1.833 | 4 | 3 | 1.333 | — | — | — | — | — | sin costos | 0.019 | — |
| 07_ninguno_acierta | 7 | 7 | 3 | 1.833 | 4 | 3 | 1.333 | — | — | — | — | — | sin costos | 0.019 | — |
| 08_esenciales_empeora | 7 | 7 | 3 | 1.833 | 3 | 3 | 1.000 | — | — | — | — | — | sin costos | 0.012 | — |
| 09_parejas_empeora | 4 | 8 | 4 | 2.083 | 3 | 3 | 1.000 | — | — | — | — | — | sin costos | 0.009 | — |
| 10_esenciales_y_parejas_empeoran | 9 | 9 | 4 | 2.083 | 4 | 4 | 1.000 | — | — | — | — | — | sin costos | 0.014 | — |
| 11_cebos_k4 | 6 | 30 | 16 | 3.381 | 4 | 2 | 2.000 | — | — | — | — | — | sin costos | 0.017 | — |
| 12_limite_n12 | 12 | 10 | 3 | 1.833 | 7 | 6 | 1.167 | — | — | — | — | — | sin costos | 0.024 | — |
| 13_n15_r10 | 15 | 10 | 6 | 2.450 | 3 | 2 | 1.500 | — | — | — | — | — | sin costos | 0.020 | — |
| 14_n20_r20_ralo | 20 | 20 | 5 | 2.283 | 11 | — | — | — | — | — | — | — | sin costos | 0.056 | — |
| 15_n20_r40 | 20 | 40 | 8 | 2.718 | 12 | — | — | — | — | — | — | — | sin costos | 0.076 | — |
| 16_n25_r15 | 25 | 15 | 6 | 2.450 | 5 | 4 | 1.250 | — | — | — | — | — | sin costos | 0.034 | — |
| 17_n30_r10 | 30 | 10 | 5 | 2.283 | 4 | 4 | 1.000 | — | — | — | — | — | sin costos | 0.030 | — |
| 18_n30_r30_parejas_peor | 30 | 30 | 11 | 3.020 | 6 | — | — | — | — | — | — | — | sin costos | 0.078 | — |
| 19_n24_plantado | 24 | 24 | 4 | 2.083 | 9 | — | — | — | — | — | — | — | sin costos | 0.062 | — |
| 20_rareza_acierta | 7 | 7 | 3 | 1.833 | 4 | 3 | 1.333 | — | — | — | — | — | sin costos | 0.016 | — |



### Parte 2 — tamaño de J de cada enfoque, caso por caso

Cada celda es el número de interacciones que eligió el enfoque; menos es mejor. «Óptimo» es el mínimo real (fuerza bruta con n ≤ 12; si no, subconjuntos de categorías con r ≤ 16). Las claves son los ingredientes: e = esenciales, r = rareza, p = parejas; «todo» = los tres.

| Caso | n | r | H(d) | Óptimo | Voraz base | Esenciales | Rareza | Parejas | Esenciales + rareza | Esenciales + parejas | Rareza + parejas | Los tres (enfoque D) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 02_todos_optimos | 3 | 4 | 1.500 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| 03_clasico_no_optimo | 3 | 6 | 2.083 | 2 | 3 | 2 | 3 | 2 | 2 | 2 | 2 | 2 |
| 04_solo_esenciales | 4 | 6 | 1.833 | 3 | 4 | 3 | 4 | 4 | 3 | 3 | 3 | 3 |
| 05_solo_parejas | 5 | 14 | 2.718 | 2 | 3 | 3 | 3 | 2 | 3 | 2 | 2 | 2 |
| 06_solo_todo | 7 | 7 | 1.833 | 3 | 4 | 4 | 4 | 4 | 4 | 3 | 3 | 3 |
| 07_ninguno_acierta | 7 | 7 | 1.833 | 3 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 |
| 08_esenciales_empeora | 7 | 7 | 1.833 | 3 | 3 | 4 | 3 | 3 | 3 | 3 | 3 | 3 |
| 09_parejas_empeora | 4 | 8 | 2.083 | 3 | 3 | 3 | 3 | 4 | 3 | 3 | 3 | 3 |
| 10_esenciales_y_parejas_empeoran | 9 | 9 | 2.083 | 4 | 4 | 5 | 4 | 5 | 5 | 5 | 4 | 4 |
| 11_cebos_k4 | 6 | 30 | 3.381 | 2 | 4 | 4 | 4 | 2 | 4 | 2 | 2 | 2 |
| 12_limite_n12 | 12 | 10 | 1.833 | 6 | 7 | 6 | 6 | 6 | 6 | 6 | 6 | 6 |
| 13_n15_r10 | 15 | 10 | 2.450 | 2 | 3 | 3 | 3 | 2 | 3 | 2 | 2 | 2 |
| 14_n20_r20_ralo | 20 | 20 | 2.283 | — | 11 | 10 | 10 | 11 | 10 | 10 | 10 | 10 |
| 15_n20_r40 | 20 | 40 | 2.718 | — | 12 | 10 | 10 | 11 | 10 | 10 | 10 | 10 |
| 16_n25_r15 | 25 | 15 | 2.450 | 4 | 5 | 5 | 4 | 4 | 4 | 4 | 4 | 4 |
| 17_n30_r10 | 30 | 10 | 2.283 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 |
| 18_n30_r30_parejas_peor | 30 | 30 | 3.020 | — | 6 | 6 | 7 | 7 | 7 | 7 | 7 | 7 |
| 19_n24_plantado | 24 | 24 | 2.083 | — | 9 | 7 | 6 | 9 | 6 | 6 | 6 | 6 |
| 20_rareza_acierta | 7 | 7 | 1.833 | 3 | 4 | 4 | 3 | 4 | 3 | 4 | 3 | 3 |

### Parte 2 — tiempo de cada enfoque (ms), caso por caso

| Caso | Voraz base | Esenciales | Rareza | Parejas | Esenciales + rareza | Esenciales + parejas | Rareza + parejas | Los tres (enfoque D) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 02_todos_optimos | 0.011 | 0.010 | 0.031 | 0.016 | 0.007 | 0.006 | 0.037 | 0.007 |
| 03_clasico_no_optimo | 0.010 | 0.008 | 0.024 | 0.012 | 0.006 | 0.005 | 0.027 | 0.006 |
| 04_solo_esenciales | 0.011 | 0.008 | 0.033 | 0.019 | 0.007 | 0.009 | 0.046 | 0.012 |
| 05_solo_parejas | 0.012 | 0.013 | 0.038 | 0.024 | 0.031 | 0.030 | 0.046 | 0.042 |
| 06_solo_todo | 0.019 | 0.029 | 0.076 | 0.052 | 0.038 | 0.047 | 0.118 | 0.072 |
| 07_ninguno_acierta | 0.018 | 0.017 | 0.058 | 0.040 | 0.047 | 0.058 | 0.135 | 0.130 |
| 08_esenciales_empeora | 0.012 | 0.014 | 0.040 | 0.026 | 0.024 | 0.019 | 0.093 | 0.065 |
| 09_parejas_empeora | 0.010 | 0.009 | 0.023 | 0.020 | 0.008 | 0.007 | 0.043 | 0.008 |
| 10_esenciales_y_parejas_empeoran | 0.016 | 0.018 | 0.051 | 0.054 | 0.055 | 0.051 | 0.155 | 0.109 |
| 11_cebos_k4 | 0.019 | 0.020 | 0.060 | 0.028 | 0.050 | 0.026 | 0.059 | 0.061 |
| 12_limite_n12 | 0.026 | 0.020 | 0.090 | 0.085 | 0.064 | 0.056 | 0.307 | 0.202 |
| 13_n15_r10 | 0.028 | 0.029 | 0.097 | 0.078 | 0.067 | 0.065 | 0.237 | 0.221 |
| 14_n20_r20_ralo | 0.080 | 0.212 | 0.335 | 0.408 | 0.204 | 0.251 | 1.718 | 0.915 |
| 15_n20_r40 | 0.108 | 0.051 | 0.267 | 0.433 | 0.067 | 0.080 | 1.463 | 0.272 |
| 16_n25_r15 | 0.052 | 0.056 | 0.149 | 0.237 | 0.131 | 0.229 | 0.913 | 0.904 |
| 17_n30_r10 | 0.052 | 0.047 | 0.149 | 0.254 | 0.127 | 0.250 | 1.503 | 1.598 |
| 18_n30_r30_parejas_peor | 0.081 | 0.086 | 0.366 | 0.615 | 0.298 | 0.614 | 2.323 | 2.300 |
| 19_n24_plantado | 0.065 | 0.044 | 0.196 | 0.442 | 0.130 | 0.172 | 1.279 | 0.591 |
| 20_rareza_acierta | 0.020 | 0.022 | 0.053 | 0.042 | 0.048 | 0.040 | 0.115 | 0.135 |

