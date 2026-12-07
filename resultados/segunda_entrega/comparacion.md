# Comparación de resultados

Versión del código: b65035c · Generado: 2026-12-06 22:36:31 · Casos: 4

El mínimo real (óptimo) de la Parte 2 y de la variante se calcula por fuerza bruta con n ≤ 12 y, si no, por subconjuntos de categorías con r ≤ 16; en la Parte 1 solo por fuerza bruta con n ≤ 12. Donde no se puede calcular aparece «—».

No aplica la Parte 1 en 1 casos (no traen sus datos; se analizan solo con la otra parte): variante_2.

## Resumen

- **Parte 1:** la DP coincidió con la fuerza bruta en 3 de 3 casos con n ≤ 12 (debe ser siempre: es exacta). La duración de la cadena bajó en promedio 0.0 % (entre 0.0 % y 0.0 %), usando en promedio el 100 % del presupuesto B.
- **Parte 2:** el voraz fue óptimo en 4 de 4 casos con mínimo real; razón máxima 1.000; casos que superan H(d): 0.
- **Variante 1:** el voraz ponderado fue óptimo en 2 de 4 casos con mínimo real; razón máxima 1.429; casos que superan H(d): 0.
- **Parte 2 vs Variante 1:** la variante salió más barata que el J de la Parte 2 en 1 de 4 casos (ahorro medio 2 %), igual en 2 y más cara en 1.
- **Variante 2:** usar el voraz para auditar hizo perder ahorro en 1 de 1 casos (pérdida máxima 4).
- **Variante 3:** la heurística fue óptima en 1 de 2 casos (brecha máxima 9).
- **Variante 4:** la heurística fue óptima en 0 de 1 casos (brecha máxima 3).

### Parte 1 — las dos tablas de la DP

- **3 casos.** Las dos tablas cupieron en 3 y dieron el mismo ahorro en 3 (debe ser siempre: las dos son exactas).
- **Solo por valor:** 0 casos (la tabla por presupuesto no cabe). **Ninguna cabe:** 0 (se informa que la tabla es demasiado grande).
- **Contra la fuerza bruta (n ≤ 12), 3 casos:** por presupuesto acertó 3, por valor acertó 3.

| Relación | Casos | Con las dos tablas | Celdas (presupuesto) | Celdas (valor) | Tiempo presupuesto (ms) | Tiempo valor (ms) | La de menos celdas fue más rápida |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| B menor que D | 3 | 3 | 172 | 528 | 0.054 | 0.092 | 3 de 3 |
| B igual a D | 0 | 0 | — | — | — | — | — |
| B mayor que D | 0 | 0 | — | — | — | — | — |

### Parte 2 — los ocho enfoques del voraz

- **4 casos factibles**, 4 con mínimo real (fuerza bruta con n ≤ 12; si no, subconjuntos de categorías con r ≤ 16). Comprobación independiente de la cobertura: 0 de 32 ejecuciones no cubrieron todas las categorías (debe ser 0).

«No llegó al mínimo» cuenta los casos con óptimo en que el enfoque usó más interacciones que el mínimo. «Contra el voraz base» cuenta en cuántos casos usó menos (mejor), igual o más (peor).

| Enfoque | No llegó al mínimo | Contra el voraz base (mejor / igual / peor) | Razón máxima al óptimo | Pasó de H(d) | Tiempo medio (ms) |
| --- | :---: | :---: | ---: | ---: | ---: |
| Voraz base | 0 de 4 | — (es la referencia) | 1.000 | 0 | 0.012 |
| Esenciales | 0 de 4 | 0 / 4 / 0 | 1.000 | 0 | 0.011 |
| Rareza | 0 de 4 | 0 / 4 / 0 | 1.000 | 0 | 0.034 |
| Parejas | 0 de 4 | 0 / 4 / 0 | 1.000 | 0 | 0.028 |
| Esenciales + rareza | 0 de 4 | 0 / 4 / 0 | 1.000 | 0 | 0.027 |
| Esenciales + parejas | 0 de 4 | 0 / 4 / 0 | 1.000 | 0 | 0.026 |
| Rareza + parejas | 0 de 4 | 0 / 4 / 0 | 1.000 | 0 | 0.111 |
| Los tres (enfoque D) | 0 de 4 | 0 / 4 / 0 | 1.000 | 0 | 0.108 |

No llegó al mínimo, según la densidad (casos con óptimo de cada una):

| Enfoque | ralo (0 casos) | medio (2 casos) | denso (2 casos) |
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

- **4 casos**.
- **Contra el mínimo real** (4 casos con mínimo calculado): llegó al mínimo en 2; razón máxima 1.429; casos que superan H(d): 0.
- **Contra el J de la Parte 2:** salió más barata en 1 casos (ahorro medio 2 %), igual en 2 y más cara en 1.


## Detalle por caso

## Parte 1 — Aceleración de la cadena (DP exacta)

La DP es exacta: su ahorro debe coincidir siempre con el de la fuerza bruta (que solo se calcula con n ≤ 12). «Tabla usada» es la que da la solución del caso: la de presupuesto si cabe en memoria; si no, la de valor. «Reducción» = cuánto bajó la duración de la cadena; «Presupuesto usado» = costo de las etapas aceleradas sobre B.

| Caso | n | B | Tabla usada | Etapas aceleradas | Costo usado | Presupuesto usado | Ahorro DP | Ahorro fuerza bruta | ¿Coinciden? | Duración inicial → final | Reducción | Tiempo DP (ms) |
| --- | ---: | ---: | :---: | --- | ---: | ---: | ---: | ---: | :---: | --- | ---: | ---: |
| variante_1 | 10 | 0 | presupuesto | [] | 0 | — | 0 | 0 | sí | 90 → 90 | 0.0 % | 0.047 |
| variante_3 | 10 | 20 | presupuesto | [2, 3, 4, 5, 7] | 20 | 100 % | 28 | 28 | sí | 127 → 99 | no es cadena | 0.052 |
| variante_4 | 10 | 24 | presupuesto | [1, 3, 4, 7, 9, 10] | 24 | 100 % | 34 | 34 | sí | 111 → 77 | no es cadena | 0.063 |

## Parte 2 (mínimo número) vs Variante 1 (mínimo costo)

«Costo del J de la Parte 2» = lo que costaría auditar, con los costos a_j, las interacciones que elige el voraz de la Parte 2. «Ahorro» = cuánto más barato sale el voraz ponderado.

| Caso | n | r | d | H(d) | P2: \|J\| | P2: óptimo | P2: razón | V1: \|J\| | V1: costo | V1: óptimo | V1: razón | Costo del J de la P2 | Ahorro de la V1 | P2 (ms) | V1 (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| variante_1 | 10 | 8 | 3 | 1.833 | 3 | 3 | 1.000 | 4 | 14 | 13 | 1.077 | 13 | -1 (-8 %) | 0.023 | 0.124 |
| variante_2 | 10 | 6 | 4 | 2.083 | 2 | 2 | 1.000 | 3 | 10 | 7 | 1.429 | 12 | 2 (17 %) | 0.011 | 0.018 |
| variante_3 | 10 | 1 | 1 | 1.000 | 1 | 1 | 1.000 | 1 | 1 | 1 | 1.000 | 1 | 0 (0 %) | 0.007 | 0.009 |
| variante_4 | 10 | 1 | 1 | 1.000 | 1 | 1 | 1.000 | 1 | 1 | 1 | 1.000 | 1 | 0 (0 %) | 0.007 | 0.009 |


## Variante 2 — Presupuesto conjunto de auditoría y aceleración

a* es el costo mínimo de auditar; lo que sobra (B − a*) va a la mochila. «Pérdida» es el ahorro que se deja de obtener si la auditoría la hace el voraz.

| Caso | Auditoría | B | a* | Costo del voraz | Ahorro | Ahorro con voraz | Pérdida | Tiempo (ms) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| variante_2 | única | 30 | 7 | 10 | 31 | 27 | 4 | 1.825 |

## Variante 3 — Etapas en paralelo

| Caso | n | m | B | Sin acelerar | Óptimo | Heurística | Brecha | Exacto (ms) | Heurística (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| variante_1 | 10 | 9 | 0 | 90 | 90 | 90 | 0 | 0.708 | 0.020 |
| variante_3 | 10 | 11 | 20 | 69 | 48 | 57 | 9 | 2.709 | 0.060 |

## Variante 4 — Ramas que se cruzan

| Caso | n | m | B | Sin acelerar | Óptimo | Heurística | Brecha | Exacto (ms) | Heurística (ms) | Mochila 1 ruta: promete | Mochila 1 ruta: flujo |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| variante_4 | 10 | 16 | 24 | 75 | 49 | 52 | 3 | 5.189 | 0.072 | 42 | 49 |

### Parte 1 — DP por presupuesto y por valor, caso por caso

Las dos tablas son exactas: cuando las dos caben deben dar el mismo ahorro. «Celdas» es el tamaño de cada tabla; «—» = no cabe (límite 10000000 celdas) y no se corrió. La solución del caso es la tabla por presupuesto si cabe; si no, la de valor.

| Caso | n | B | D | Celdas presupuesto | Celdas valor | Ahorro presupuesto | Ahorro valor | ¿Coinciden? | Tiempo presupuesto (ms) | Tiempo valor (ms) | Solución del caso |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: | ---: | --- |
| variante_1 | 10 | 0 | 30 | 11 | 341 | 0 | 0 | sí | 0.047 | 0.126 | por presupuesto |
| variante_3 | 10 | 20 | 58 | 231 | 649 | 28 | 28 | sí | 0.052 | 0.080 | por presupuesto |
| variante_4 | 10 | 24 | 53 | 275 | 594 | 34 | 34 | sí | 0.063 | 0.070 | por presupuesto |

### Parte 2 — tamaño de J de cada enfoque, caso por caso

Cada celda es el número de interacciones que eligió el enfoque; menos es mejor. «Óptimo» es el mínimo real (fuerza bruta con n ≤ 12; si no, subconjuntos de categorías con r ≤ 16). Las claves son los ingredientes: e = esenciales, r = rareza, p = parejas; «todo» = los tres.

| Caso | n | r | H(d) | Óptimo | Voraz base | Esenciales | Rareza | Parejas | Esenciales + rareza | Esenciales + parejas | Rareza + parejas | Los tres (enfoque D) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| variante_1 | 10 | 8 | 1.833 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 |
| variante_2 | 10 | 6 | 2.083 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| variante_3 | 10 | 1 | 1.000 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| variante_4 | 10 | 1 | 1.000 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |

### Parte 2 — tiempo de cada enfoque (ms), caso por caso

| Caso | Voraz base | Esenciales | Rareza | Parejas | Esenciales + rareza | Esenciales + parejas | Rareza + parejas | Los tres (enfoque D) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| variante_1 | 0.018 | 0.018 | 0.057 | 0.051 | 0.047 | 0.042 | 0.191 | 0.198 |
| variante_2 | 0.012 | 0.011 | 0.036 | 0.028 | 0.030 | 0.026 | 0.095 | 0.092 |
| variante_3 | 0.007 | 0.007 | 0.022 | 0.017 | 0.016 | 0.013 | 0.094 | 0.077 |
| variante_4 | 0.012 | 0.007 | 0.021 | 0.014 | 0.016 | 0.023 | 0.066 | 0.065 |

