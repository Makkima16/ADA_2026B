# Comparación de resultados

Versión del código: 67489de (con cambios sin commit) · Generado: 2026-12-07 07:25:15 · Casos: 2

El mínimo real (óptimo) de la Parte 2 y de la variante se calcula por fuerza bruta con n ≤ 12 y, si no, por subconjuntos de categorías con r ≤ 16; en la Parte 1 solo por fuerza bruta con n ≤ 12. Donde no se puede calcular aparece «—».

No aplica la Parte 2 en 2 casos (no traen sus datos; se analizan solo con la otra parte): guia_cruces_valores_propios, simulado_cruces.

## Resumen

- **Parte 1:** la DP coincidió con la fuerza bruta en 2 de 2 casos con n ≤ 12 (debe ser siempre: es exacta). 
- **Variante 4:** la heurística fue óptima en 0 de 2 casos (brecha máxima 7).

### Parte 1 — las dos tablas de la DP

- **2 casos.** Las dos tablas cupieron en 2 y dieron el mismo ahorro en 2 (debe ser siempre: las dos son exactas).
- **Solo por valor:** 0 casos (la tabla por presupuesto no cabe). **Ninguna cabe:** 0 (se informa que la tabla es demasiado grande).
- **Contra la fuerza bruta (n ≤ 12), 2 casos:** por presupuesto acertó 2, por valor acertó 2.

| Relación | Casos | Con las dos tablas | Celdas (presupuesto) | Celdas (valor) | Tiempo presupuesto (ms) | Tiempo valor (ms) | La de menos celdas fue más rápida |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| B menor que D | 2 | 2 | 56 | 252 | 0.025 | 0.042 | 2 de 2 |
| B igual a D | 0 | 0 | — | — | — | — | — |
| B mayor que D | 0 | 0 | — | — | — | — | — |




## Detalle por caso

## Parte 1 — Aceleración de la cadena (DP exacta)

La DP es exacta: su ahorro debe coincidir siempre con el de la fuerza bruta (que solo se calcula con n ≤ 12). «Tabla usada» es la que da la solución del caso: la de presupuesto si cabe en memoria; si no, la de valor. «Reducción» = cuánto bajó la duración de la cadena; «Presupuesto usado» = costo de las etapas aceleradas sobre B.

| Caso | n | B | Tabla usada | Etapas aceleradas | Costo usado | Presupuesto usado | Ahorro DP | Ahorro fuerza bruta | ¿Coinciden? | Duración inicial → final | Reducción | Tiempo DP (ms) |
| --- | ---: | ---: | :---: | --- | ---: | ---: | ---: | ---: | :---: | --- | ---: | ---: |
| guia_cruces_valores_propios | 6 | 7 | presupuesto | [1, 3] | 7 | 100 % | 9 | 9 | sí | 34 → 25 | no es cadena | 0.030 |
| simulado_cruces | 6 | 7 | presupuesto | [1, 2, 4, 5] | 7 | 100 % | 33 | 33 | sí | 57 → 24 | no es cadena | 0.020 |

## Variante 4 — Ramas que se cruzan

| Caso | n | m | B | Sin acelerar | Óptimo | Heurística | Brecha | Exacto (ms) | Heurística (ms) | Mochila 1 ruta: promete | Mochila 1 ruta: flujo |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| guia_cruces_valores_propios | 6 | 8 | 7 | 24 | 15 | 22 | 7 | 0.107 | 0.035 | 15 | 22 |
| simulado_cruces | 6 | 8 | 7 | 37 | 16 | 22 | 6 | 0.225 | 0.043 | 12 | 30 |

### Parte 1 — DP por presupuesto y por valor, caso por caso

Las dos tablas son exactas: cuando las dos caben deben dar el mismo ahorro. «Celdas» es el tamaño de cada tabla; «—» = no cabe (límite 10000000 celdas) y no se corrió. La solución del caso es la tabla por presupuesto si cabe; si no, la de valor.

| Caso | n | B | D | Celdas presupuesto | Celdas valor | Ahorro presupuesto | Ahorro valor | ¿Coinciden? | Tiempo presupuesto (ms) | Tiempo valor (ms) | Solución del caso |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: | ---: | --- |
| guia_cruces_valores_propios | 6 | 7 | 23 | 56 | 168 | 9 | 9 | sí | 0.030 | 0.040 | por presupuesto |
| simulado_cruces | 6 | 7 | 47 | 56 | 336 | 33 | 33 | sí | 0.020 | 0.044 | por presupuesto |


