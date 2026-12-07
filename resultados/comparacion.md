# Comparación de resultados

Versión del código: 6e79d9d (con cambios sin commit) · Generado: 2026-12-06 19:16:39 · Casos: 5

El mínimo real (óptimo) de la Parte 2 y de la variante se calcula por fuerza bruta con n ≤ 12 y, si no, por subconjuntos de categorías con r ≤ 16; en la Parte 1 solo por fuerza bruta con n ≤ 12. Donde no se puede calcular aparece «—».

No aplica la Parte 1 en 1 casos (no traen sus datos; se analizan solo con la otra parte): variante_2.

## Resumen

- **Parte 1:** la DP coincidió con la fuerza bruta en 3 de 3 casos con n ≤ 12 (debe ser siempre: es exacta). La duración de la cadena bajó en promedio 15.9 % (entre 0.0 % y 30.6 %), usando en promedio el 100 % del presupuesto B.
- **Parte 2:** el voraz fue óptimo en 5 de 5 casos con mínimo real; razón máxima 1.000; casos que superan H(d): 0.
- **Variante 1:** el voraz ponderado fue óptimo en 2 de 5 casos con mínimo real; razón máxima 1.429; casos que superan H(d): 0.
- **Parte 2 vs Variante 1:** la variante salió más barata que el J de la Parte 2 en 2 de 5 casos (ahorro medio 3 %), igual en 2 y más cara en 1.
- **Variante 2:** 3 corridas con solución; la pérdida real quedó dentro de la cota en 3 de 3.
- **Variante 3:** la heurística dio la duración óptima en 2 de 4 casos con exacto.

### Parte 1 — las dos tablas de la DP

- **4 casos.** Las dos tablas cupieron en 4 y dieron el mismo ahorro en 4 (debe ser siempre: las dos son exactas).
- **Solo por valor:** 0 casos (la tabla por presupuesto no cabe). **Ninguna cabe:** 0 (se informa que la tabla es demasiado grande).
- **Contra la fuerza bruta (n ≤ 12), 3 casos:** por presupuesto acertó 3, por valor acertó 3.

| Relación | Casos | Con las dos tablas | Celdas (presupuesto) | Celdas (valor) | Tiempo presupuesto (ms) | Tiempo valor (ms) | La de menos celdas fue más rápida |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| B menor que D | 4 | 4 | 512 | 1268 | 0.084 | 0.152 | 4 de 4 |
| B igual a D | 0 | 0 | — | — | — | — | — |
| B mayor que D | 0 | 0 | — | — | — | — | — |

### Parte 2 — los ocho enfoques del voraz

- **5 casos factibles**, 5 con mínimo real (fuerza bruta con n ≤ 12; si no, subconjuntos de categorías con r ≤ 16). Comprobación independiente de la cobertura: 0 de 40 ejecuciones no cubrieron todas las categorías (debe ser 0).

«No llegó al mínimo» cuenta los casos con óptimo en que el enfoque usó más interacciones que el mínimo. «Contra el voraz base» cuenta en cuántos casos usó menos (mejor), igual o más (peor).

| Enfoque | No llegó al mínimo | Contra el voraz base (mejor / igual / peor) | Razón máxima al óptimo | Pasó de H(d) | Tiempo medio (ms) |
| --- | :---: | :---: | ---: | ---: | ---: |
| Voraz base | 0 de 5 | — (es la referencia) | 1.000 | 0 | 0.021 |
| Esenciales | 0 de 5 | 0 / 5 / 0 | 1.000 | 0 | 0.017 |
| Rareza | 0 de 5 | 0 / 5 / 0 | 1.000 | 0 | 0.050 |
| Parejas | 0 de 5 | 0 / 5 / 0 | 1.000 | 0 | 0.069 |
| Esenciales + rareza | 0 de 5 | 0 / 5 / 0 | 1.000 | 0 | 0.048 |
| Esenciales + parejas | 0 de 5 | 0 / 5 / 0 | 1.000 | 0 | 0.050 |
| Rareza + parejas | 0 de 5 | 0 / 5 / 0 | 1.000 | 0 | 0.196 |
| Los tres (enfoque D) | 0 de 5 | 0 / 5 / 0 | 1.000 | 0 | 0.177 |

No llegó al mínimo, según la densidad (casos con óptimo de cada una):

| Enfoque | ralo (0 casos) | medio (3 casos) | denso (2 casos) |
| --- | :---: | :---: | :---: |
| Voraz base | 0 | 0 | 0 |
| Esenciales | 0 | 0 | 0 |
| Rareza | 0 | 0 | 0 |
| Parejas | 0 | 0 | 0 |
| Esenciales + rareza | 0 | 0 | 0 |
| Esenciales + parejas | 0 | 0 | 0 |
| Rareza + parejas | 0 | 0 | 0 |
| Los tres (enfoque D) | 0 | 0 | 0 |

### Variante 1 — voraz ponderado, solo completas

- **5 casos**.
- **Contra el mínimo real** (5 casos con mínimo calculado): llegó al mínimo en 2; razón máxima 1.429; casos que superan H(d): 0.
- **Contra el J de la Parte 2:** salió más barata en 2 casos (ahorro medio 3 %), igual en 2 y más cara en 1.

### Variante 1 — voraz ponderado, con parciales (extensión)

- **1 casos**; en 0 el voraz eligió la parcial y la completa de una misma interacción y se depuró.
- **Contra el mínimo real** (1 casos con mínimo calculado): llegó al mínimo en 0; razón máxima 1.083; casos que superan H(d): 0.
- **Contra la versión solo completas:** salió más barata en 1 casos (ahorro medio 4 %), igual en 0 y más cara en 0.

## Detalle por caso

## Parte 1 — Aceleración de la cadena (DP exacta)

La DP es exacta: su ahorro debe coincidir siempre con el de la fuerza bruta (que solo se calcula con n ≤ 12). «Tabla usada» es la que da la solución del caso: la de presupuesto si cabe en memoria; si no, la de valor. «Reducción» = cuánto bajó la duración de la cadena; «Presupuesto usado» = costo de las etapas aceleradas sobre B.

| Caso | n | B | Tabla usada | Etapas aceleradas | Costo usado | Presupuesto usado | Ahorro DP | Ahorro fuerza bruta | ¿Coinciden? | Duración inicial → final | Reducción | Tiempo DP (ms) |
| --- | ---: | ---: | :---: | --- | ---: | ---: | ---: | ---: | :---: | --- | ---: | ---: |
| entrada_G3_mochila_20_nodos | 20 | 72 | presupuesto | [2, 3, 4, 6, 8, 12] | 72 | 100 % | 55 | — | — | 501 → 446 | 11.0 % | 0.224 |
| variante_1 | 10 | 0 | presupuesto | [] | 0 | — | 0 | 0 | sí | 90 → 90 | 0.0 % | 0.018 |
| variante_3 | 10 | 20 | presupuesto | [2, 3, 4, 5, 7] | 20 | 100 % | 28 | 28 | sí | 127 → 99 | 22.0 % | 0.041 |
| variante_4 | 10 | 24 | presupuesto | [1, 3, 4, 7, 9, 10] | 24 | 100 % | 34 | 34 | sí | 111 → 77 | 30.6 % | 0.051 |

## Parte 2 (mínimo número) vs Variante 1 (mínimo costo)

«Costo del J de la Parte 2» = lo que costaría auditar, con los costos a_j, las interacciones que elige el voraz de la Parte 2. «Ahorro» = cuánto más barato sale el voraz ponderado.

| Caso | n | r | d | H(d) | P2: \|J\| | P2: óptimo | P2: razón | V1: \|J\| | V1: costo | V1: óptimo | V1: razón | Costo del J de la P2 | Ahorro de la V1 | P2 (ms) | V1 (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| entrada_G3_mochila_20_nodos | 20 | 12 | 4 | 2.083 | 4 | 4 | 1.000 | 4 | 27 | 26 | 1.038 | 29 | 2 (7 %) | 0.034 | 0.033 |
| variante_1 | 10 | 8 | 3 | 1.833 | 3 | 3 | 1.000 | 4 | 14 | 13 | 1.077 | 13 | -1 (-8 %) | 0.044 | 0.024 |
| variante_2 | 10 | 6 | 4 | 2.083 | 2 | 2 | 1.000 | 3 | 10 | 7 | 1.429 | 12 | 2 (17 %) | 0.009 | 0.015 |
| variante_3 | 10 | 1 | 1 | 1.000 | 1 | 1 | 1.000 | 1 | 1 | 1 | 1.000 | 1 | 0 (0 %) | 0.007 | 0.009 |
| variante_4 | 10 | 1 | 1 | 1.000 | 1 | 1 | 1.000 | 1 | 1 | 1 | 1.000 | 1 | 0 (0 %) | 0.008 | 0.011 |


## Variante 2 — Presupuesto conjunto (a* primero y DP con B − a*)

«Pérdida» = ahorro que se deja de ganar si la auditoría se hace con el voraz ponderado en vez de a*; la cota sale de que el voraz cuesta a lo sumo H(d)·a*.

| Caso | Versión | n | q | B conjunto | a* | Voraz | Etapas aceleradas | Ahorro | Duración inicial → final | Pérdida real | Cota de la pérdida | Tiempo (ms) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | --- | ---: | ---: | ---: |
| entrada_G3_mochila_20_nodos | solo completas | 20 | 20 | 100 | 26 | 27 | [2, 3, 6, 8, 10, 11] | 56 | 501 → 445 | 1 | 22 | 0.607 |
| entrada_G3_mochila_20_nodos | con parciales | 20 | 35 | 100 | 24 | 26 | [3, 4, 6, 8, 12, 16] | 58 | 501 → 443 | 2 | 20 | 0.642 |
| variante_2 | única | 10 | 10 | 30 | 7 | 10 | [1, 2, 3, 4, 5, 6] | 31 | 120 → 89 | 4 | 11 | 2.591 |

## Variante 3 — Etapas en paralelo (DAG)

El exacto prueba los 2^n subconjuntos (solo n ≤ 20); la heurística acelera en la ruta crítica la etapa de mejor d_i/c_i que quepa, sin garantía. «Brecha» = duración de la heurística menos la óptima.

| Caso | n | m | ¿Cadena? | B | Duración sin acelerar | Exacto | Heurística | Brecha | Exacto (ms) | Heurística (ms) |
| --- | ---: | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| entrada_G3_mochila_20_nodos | 20 | 19 | sí | 72 | 501 | 446 | 446 | 0 | 2002.811 | 0.114 |
| variante_1 | 10 | 9 | sí | 0 | 90 | 90 | 90 | 0 | 0.610 | 0.018 |
| variante_3 | 10 | 11 | no | 20 | 69 | 48 | 57 | 9 | 2.428 | 0.048 |
| variante_4 | 10 | 16 | no | 24 | 75 | 49 | 52 | 3 | 4.958 | 0.072 |

### Parte 1 — DP por presupuesto y por valor, caso por caso

Las dos tablas son exactas: cuando las dos caben deben dar el mismo ahorro. «Celdas» es el tamaño de cada tabla; «—» = no cabe (límite 10000000 celdas) y no se corrió. La solución del caso es la tabla por presupuesto si cabe; si no, la de valor.

| Caso | n | B | D | Celdas presupuesto | Celdas valor | Ahorro presupuesto | Ahorro valor | ¿Coinciden? | Tiempo presupuesto (ms) | Tiempo valor (ms) | Solución del caso |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: | ---: | --- |
| entrada_G3_mochila_20_nodos | 20 | 72 | 165 | 1533 | 3486 | 55 | 55 | sí | 0.224 | 0.412 | por presupuesto |
| variante_1 | 10 | 0 | 30 | 11 | 341 | 0 | 0 | sí | 0.018 | 0.053 | por presupuesto |
| variante_3 | 10 | 20 | 58 | 231 | 649 | 28 | 28 | sí | 0.041 | 0.076 | por presupuesto |
| variante_4 | 10 | 24 | 53 | 275 | 594 | 34 | 34 | sí | 0.051 | 0.068 | por presupuesto |

### Parte 2 — tamaño de J de cada enfoque, caso por caso

Cada celda es el número de interacciones que eligió el enfoque; menos es mejor. «Óptimo» es el mínimo real por fuerza bruta (solo con n ≤ 12). Las claves son los ingredientes: e = esenciales, r = rareza, p = parejas; «todo» = los tres.

| Caso | n | r | H(d) | Óptimo | Voraz base | Esenciales | Rareza | Parejas | Esenciales + rareza | Esenciales + parejas | Rareza + parejas | Los tres (enfoque D) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| entrada_G3_mochila_20_nodos | 20 | 12 | 2.083 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 4 |
| variante_1 | 10 | 8 | 1.833 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 |
| variante_2 | 10 | 6 | 2.083 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| variante_3 | 10 | 1 | 1.000 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| variante_4 | 10 | 1 | 1.000 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |

### Parte 2 — tiempo de cada enfoque (ms), caso por caso

| Caso | Voraz base | Esenciales | Rareza | Parejas | Esenciales + rareza | Esenciales + parejas | Rareza + parejas | Los tres (enfoque D) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| entrada_G3_mochila_20_nodos | 0.040 | 0.039 | 0.114 | 0.242 | 0.103 | 0.153 | 0.631 | 0.583 |
| variante_1 | 0.030 | 0.016 | 0.057 | 0.045 | 0.078 | 0.045 | 0.166 | 0.131 |
| variante_2 | 0.014 | 0.011 | 0.032 | 0.025 | 0.029 | 0.024 | 0.080 | 0.074 |
| variante_3 | 0.010 | 0.007 | 0.020 | 0.012 | 0.014 | 0.011 | 0.046 | 0.044 |
| variante_4 | 0.012 | 0.010 | 0.024 | 0.020 | 0.017 | 0.015 | 0.060 | 0.056 |

