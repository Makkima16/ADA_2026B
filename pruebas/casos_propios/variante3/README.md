# Casos propios de la Variante 3 (etapas en paralelo, DAG)

Casos de prueba propios, **no** de la profesora. Mismo formato JSON; el DAG va en `flujo` (lista de aristas `{"origen": "E01", "destino": "E02"}`). La auditoría de estos archivos es mínima (una categoría) y no es lo que se prueba.

Se generan con semilla fija (no editar a mano):

```
python3 pruebas/casos_propios/generar_casos_v2_v3.py
```

| Caso | n | Qué prueba | Resultado con el código del proyecto |
| --- | ---: | --- | --- |
| `01_contraejemplo_ramas.json` | 3 | Contraejemplo hallado por cadena_paralela/contraejemplo.py (clase «ramas», semilla 2026): dos ramas en paralelo; la heurística gasta en una rama sin bajar la duración y no llega al óptimo. | duración 6 → exacto 4, heurística 5 (brecha 1) |
| `02_contraejemplo_minimo.json` | 2 | Contraejemplo más simple hallado (clase «cualquiera»): la mejor razón d/c no es la mejor elección. | duración 7 → exacto 5, heurística 6 (brecha 1) |
| `03_cadena_igual_parte1.json` | 6 | El flujo es una cadena: la Variante 3 (exacto) debe dar lo mismo que la DP de la Parte 1. | duración 65 → exacto 55, heurística 55 (brecha 0) |
| `04_todo_en_paralelo.json` | 4 | Sin aristas: todas las etapas en paralelo; la duración es la de la etapa más larga y solo conviene acelerar esa. | duración 30 → exacto 25, heurística 25 (brecha 0) |
| `05_b_cero.json` | 5 | Presupuesto B = 0 en un DAG con ramas: no se acelera nada y la duración es la ruta más larga. | duración 22 → exacto 22, heurística 22 (brecha 0) |
| `06_dag_n12_densidad_0_3.json` | 12 | DAG aleatorio de generador_dag.generar_dag(n = 12, densidad = 0,3, semilla = 2026), presupuesto de la mitad del costo total. | duración 61 → exacto 28, heurística 28 (brecha 0) |
| `07_dag_n16_densidad_0_2.json` | 16 | DAG aleatorio de generador_dag.generar_dag(n = 16, densidad = 0,2, semilla = 2027), presupuesto de la mitad del costo total. | duración 41 → exacto 23, heurística 23 (brecha 0) |
| `08_con_ciclo.json` | 4 | A propósito MAL FORMADO: el flujo tiene un ciclo E02 -> E03 -> E04 -> E02. La lectura debe avisarlo (la evidencia de la Variante 3 dice ERROR y nombra el ciclo). | ERROR de lectura (esperado): el flujo tiene un ciclo: E03 -> E04 -> E02 -> E03 |
