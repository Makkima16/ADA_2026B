# Casos propios de la Variante 2 (presupuesto conjunto)

Casos de prueba propios, **no** de la profesora. Mismo formato JSON que el caso de la profesora; el presupuesto es `parametros.presupuesto_conjunto_aceleracion_y_auditoria`. Cada caso dice en `descripcion` qué prueba.

Se generan con semilla fija (no editar a mano):

```
python3 pruebas/casos_propios/generar_casos_v2_v3.py
```

| Caso | n | Qué prueba | Resultado con el código del proyecto |
| --- | ---: | --- | --- |
| `01_a_estrella_mayor_que_B.json` | 5 | La auditoría más barata (a* = 11) cuesta más que el presupuesto conjunto B = 10: no hay solución y se avisa. | única: no hay solución (no hay solución: el costo mínimo de auditoría (a* = 11) supera el presupuesto B = 10) |
| `02_a_estrella_igual_a_B.json` | 5 | a* = B: la auditoría óptima gasta todo y no queda nada para acelerar (ahorro 0). | única: a* = 11, ahorro 0, duración 54 → 54, pérdida con voraz 0 |
| `03_auditoria_minima.json` | 5 | E01 cubre todo y cuesta 1: a* = 1 y la Variante 2 da lo mismo que la Parte 1 con B = B conjunto − 1 = 12 (el caso de costo 0 no se puede escribir en este formato, la lectura exige a_j > 0; se prueba en tests/test_variante2.py). | única: a* = 1, ahorro 10, duración 54 → 44, pérdida con voraz 0 |
| `04_voraz_no_cabe.json` | 4 | El voraz ponderado toma E02 (1,5 por categoría), luego E03 y E04: cuesta 9 > B = 8, mientras que a* = 8 (solo E01) cabe justo. El exacto tiene solución y la pérdida con el voraz no se puede medir. | única: a* = 8, ahorro 3, duración 24 → 21, el voraz no cabe |
| `05_con_parciales.json` | 6 | Con parciales: la parcial de E01 abarata la auditoría; se miden las dos versiones (solo completas y con parciales). | solo completas: a* = 16, ahorro 18, duración 90 → 72, pérdida con voraz 3; con parciales: a* = 13, ahorro 21, duración 90 → 69, pérdida con voraz 2 |
| `06_aleatorio_n12.json` | 12 | Aleatorio con semilla 2026: 12 etapas, 8 categorías y parciales en las interacciones que cubren 2 o más. | solo completas: a* = 32, ahorro 96, duración 221 → 125, pérdida con voraz 35; con parciales: a* = 28, ahorro 103, duración 221 → 118, pérdida con voraz 5 |
