# Comparación de resultados

Versión del código: 67489de (con cambios sin commit) · Generado: 2026-12-07 07:25:15 · Casos: 2

El mínimo real (óptimo) de la Parte 2 y de la variante se calcula por fuerza bruta con n ≤ 12 y, si no, por subconjuntos de categorías con r ≤ 16; en la Parte 1 solo por fuerza bruta con n ≤ 12. Donde no se puede calcular aparece «—».

No aplica la Parte 2 en 2 casos (no traen sus datos; se analizan solo con la otra parte): guia_sin_cruce_valores_propios, simulado_sin_cruce.

## Resumen

- **Parte 1:** la DP coincidió con la fuerza bruta en 2 de 2 casos con n ≤ 12 (debe ser siempre: es exacta). La duración de la cadena bajó en promedio 22.0 % (entre 17.8 % y 26.3 %), usando en promedio el 100 % del presupuesto B.
- **Variante 3:** la heurística fue óptima en 0 de 2 casos (brecha máxima 7).

### Parte 1 — las dos tablas de la DP

- **2 casos.** Las dos tablas cupieron en 2 y dieron el mismo ahorro en 2 (debe ser siempre: las dos son exactas).
- **Solo por valor:** 0 casos (la tabla por presupuesto no cabe). **Ninguna cabe:** 0 (se informa que la tabla es demasiado grande).
- **Contra la fuerza bruta (n ≤ 12), 2 casos:** por presupuesto acertó 2, por valor acertó 2.

| Relación | Casos | Con las dos tablas | Celdas (presupuesto) | Celdas (valor) | Tiempo presupuesto (ms) | Tiempo valor (ms) | La de menos celdas fue más rápida |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| B menor que D | 2 | 2 | 25 | 110 | 0.029 | 0.038 | 2 de 2 |
| B igual a D | 0 | 0 | — | — | — | — | — |
| B mayor que D | 0 | 0 | — | — | — | — | — |




## Detalle por caso

## Parte 1 — Aceleración de la cadena (DP exacta)

La DP es exacta: su ahorro debe coincidir siempre con el de la fuerza bruta (que solo se calcula con n ≤ 12). «Tabla usada» es la que da la solución del caso: la de presupuesto si cabe en memoria; si no, la de valor. «Reducción» = cuánto bajó la duración de la cadena; «Presupuesto usado» = costo de las etapas aceleradas sobre B.

| Caso | n | B | Tabla usada | Etapas aceleradas | Costo usado | Presupuesto usado | Ahorro DP | Ahorro fuerza bruta | ¿Coinciden? | Duración inicial → final | Reducción | Tiempo DP (ms) |
| --- | ---: | ---: | :---: | --- | ---: | ---: | ---: | ---: | :---: | --- | ---: | ---: |
| guia_sin_cruce_valores_propios | 4 | 4 | presupuesto | [3] | 4 | 100 % | 10 | 10 | sí | 38 → 28 | 26.3 % | 0.044 |
| simulado_sin_cruce | 4 | 4 | presupuesto | [3] | 4 | 100 % | 8 | 8 | sí | 45 → 37 | 17.8 % | 0.013 |

## Variante 3 — Etapas en paralelo

| Caso | n | m | B | Sin acelerar | Óptimo | Heurística | Brecha | Exacto (ms) | Heurística (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| guia_sin_cruce_valores_propios | 4 | 4 | 4 | 38 | 28 | 35 | 7 | 0.026 | 0.023 |
| simulado_sin_cruce | 4 | 4 | 4 | 45 | 37 | 42 | 5 | 0.023 | 0.019 |

### Parte 1 — DP por presupuesto y por valor, caso por caso

Las dos tablas son exactas: cuando las dos caben deben dar el mismo ahorro. «Celdas» es el tamaño de cada tabla; «—» = no cabe (límite 10000000 celdas) y no se corrió. La solución del caso es la tabla por presupuesto si cabe; si no, la de valor.

| Caso | n | B | D | Celdas presupuesto | Celdas valor | Ahorro presupuesto | Ahorro valor | ¿Coinciden? | Tiempo presupuesto (ms) | Tiempo valor (ms) | Solución del caso |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: | ---: | --- |
| guia_sin_cruce_valores_propios | 4 | 4 | 22 | 25 | 115 | 10 | 10 | sí | 0.044 | 0.047 | por presupuesto |
| simulado_sin_cruce | 4 | 4 | 20 | 25 | 105 | 8 | 8 | sí | 0.013 | 0.028 | por presupuesto |


