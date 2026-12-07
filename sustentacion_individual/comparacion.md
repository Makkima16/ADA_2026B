# Comparación de resultados

Versión del código: 9e922d5 (con cambios sin commit) · Generado: 2026-12-07 11:19:25 · Casos: 1

El mínimo real (óptimo) de la Parte 2 y de la variante se calcula por fuerza bruta con n ≤ 12 y, si no, por subconjuntos de categorías con r ≤ 16; en la Parte 1 solo por fuerza bruta con n ≤ 12. Donde no se puede calcular aparece «—».

## Resumen

- **Variante 2:** usar el voraz para auditar hizo perder ahorro en 1 de 1 casos (pérdida máxima 41).





## Detalle por caso

## Variante 2 — Presupuesto conjunto de auditoría y aceleración

a* es el costo mínimo de auditar; lo que sobra (B − a*) va a la mochila. «Pérdida» es el ahorro que se deja de obtener si la auditoría la hace el voraz.

| Caso | Auditoría | B | a* | Costo del voraz | Ahorro | Ahorro con voraz | Pérdida | Tiempo (ms) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| variante_2 | única | 109 | 61 | 74 | 227 | 186 | 41 | 123.411 |



