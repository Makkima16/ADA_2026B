# Proyecto ADA 2026-B — Ruta crítica y auditoría (Grupo 3)

Proyecto semestral de Análisis y Diseño de Algoritmos, Universidad de Caldas. **Entrega final: 9 de diciembre de 2026.**

El proyecto estudia dos problemas de optimización NP-difíciles de un mismo escenario: un flujo de trabajo que procesa cada solicitud por una cadena de etapas y que, además, debe decidir qué solicitudes auditar. Para cada problema y sus tres variantes se formaliza, se demuestra su dificultad, se resuelve y se justifica con rigor (deducción de T(n) y validación experimental) qué tan eficiente es la solución.

## Inicio rápido (lo que hay que correr)

Requiere **Python 3.8 o superior**. El código usa solo la librería estándar; las pruebas necesitan `pytest`. Todos los comandos se ejecutan **desde la raíz del proyecto** (la carpeta de este README).

```
python3 -m venv .venv && source .venv/bin/activate        # opcional (en Windows: .venv\Scripts\activate)
pip install -r requirements.txt                            # solo pytest

python3 run_all.py --casos casos/ data/data-segunda-entrega/g3/ --salida resultados/
python3 -m pytest tests/
python3 frontend/servidor.py                               # visor en http://127.0.0.1:8765 (gráficas en /graficas)
```

El primer comando es **el único necesario para regenerar todas las evidencias** de la entrega:

1. Corre cada caso de las carpetas dadas en la **Parte 1**, la **Parte 2** y las **Variantes 1, 2 y 3** (cada una solo si el caso trae sus datos; si no, la fila dice «no aplica»).
2. Escribe en `resultados/`, por caso y por parte, un archivo con **resultado, tiempo y traza** (`<caso>_parte1.txt`, `_parte2.txt`, `_variante1.txt`, `_variante2.txt`, `_variante3.txt`, …), además de `resumen.csv`, `comparacion.md`, `resumen_enfoques.json` y `version.txt` (commit con el que se generó todo).
3. **Vacía y reescribe** `resultados/mediciones/` corriendo todos los experimentos de las gráficas (semilla 2026, mediana de 7 corridas). Tarda alrededor de un minuto y medio; casi todo es el exacto de la Variante 3.
4. **Abre la interfaz** (el visor) en el navegador, en http://127.0.0.1:8765, y la deja corriendo hasta que se presione Ctrl+C. Con `--sin-visor` no la abre.

Antes de empezar revisa que estén todos los archivos nuevos; si falta alguno o sigue en su versión vieja, dice cuál y no corre nada.

Al terminar imprime `Listo: N casos, M evidencias, 0 errores`. Opciones útiles: `--sin-mediciones` (solo los casos, unos segundos), `--sin-visor` (no abrir la interfaz al final), `--puerto N`, `--partes parte1 parte2 variante variante2 variante3` (solo esas), `--sin-enfoques`, `--lista ARCHIVO` y `--sin-tabla`. El detalle de cada comando está en [`COMANDOS.md`](COMANDOS.md).

Para ver las gráficas: con el visor abierto, ir a **Gráficas** (`/graficas`), elegir la parte y usar «Descargar imagen (.svg y .png)» en cada panel. Las figuras del informe salen de ahí.

## Los problemas

### Parte 1 — Aceleración óptima de la cadena (Mochila 0/1)

- **Entrada:** n etapas con t_i, c_i, d_i (0 ≤ d_i ≤ t_i) y un presupuesto entero B.
- **Objetivo:** elegir A con Σ_{i∈A} c_i ≤ B que maximice Σ_{i∈A} d_i; la duración final es Σ t_i − Σ_{i∈A} d_i.
- **Exacto:** programación dinámica DP[i][b] = max(DP[i−1][b], DP[i−1][b−c_i] + d_i). **T(n, B) = O(n·B)**, pseudo-polinomial (B ocupa log₂B bits; NP-difícil en sentido débil).
- **NP-dureza:** reducción **desde** Mochila 0/1 (c_i = w_i, d_i = t_i = v_i, B = W, L = Σv_i − V).

### Parte 2 — Cobertura mínima de auditoría (Set Cover)

- **Entrada:** n interacciones, r categorías de riesgo; la interacción j cubre S_j. Se verifica la factibilidad en O(n·r) antes de todo.
- **Aproximado (voraz):** elige la que cubre más categorías aún sin cubrir. Garantía **H(d) = 1 + 1/2 + … + 1/d ≤ ln r + 1** (Johnson, 1974; Chvátal, 1979). **T(n, r) = O(n·r·min(n, r))** (más ajustada que O(n·r²); ambas correctas).
- **Exacto (solo para verificar):** fuerza bruta con n ≤ 12 y, si n > 12 y r ≤ 16, mínimo por subconjuntos de categorías.
- **NP-dureza:** reducción **desde** Cobertura de Vértices (aristas = categorías, vértices = interacciones, mismo k).

### Variante 1 — Auditoría ponderada por costo

Cada interacción cuesta a_j > 0; se cubre todo con costo mínimo. El voraz elige la de **menor costo por categoría nueva**; conserva la cota H(d) (Chvátal, 1979) y cuesta O(n·r·min(n, r)). El caso de la profesora trae dos variaciones por interacción (parcial y completa); como no está confirmado cuál usar, **se miden las dos versiones**: «solo completas» (la principal, n opciones) y «con parciales» (q opciones, cada variación es una opción; el resultado se depura para no pagar dos veces la misma interacción), con T = O(q·r·min(q, r)).

### Variante 2 — Presupuesto conjunto para auditar y acelerar

Un solo presupuesto B (campo `presupuesto_conjunto_aceleracion_y_auditoria`). El exacto calcula el costo mínimo de auditoría **a\*** y luego la DP con **B − a\***; si a\* > B no hay solución y se avisa. Se compara con auditar con el voraz (que gasta hasta H(d)·a\*) y se reporta la pérdida de ahorro y su cota.

### Variante 3 — Etapas en paralelo (DAG)

Las etapas forman un grafo acíclico dirigido (campo `flujo`, m aristas). La duración es la ruta más larga, **O(n + m)** por orden topológico. **Exacto:** enumeración de subconjuntos, **O(2ⁿ·(n + m))**, solo n ≤ 20. **Heurística:** acelera en la ruta crítica la etapa de mejor d_i/c_i que quepa, **O(n·(n + m))**, sin garantía (hay contraejemplo). Es NP-difícil porque la cadena es un caso particular; la versión general es fuertemente NP-difícil (De et al., 1997).

### Validación experimental

Cada algoritmo se mide en al menos 5 tamaños con semilla fija y la mediana de 7 corridas (`src/registro_mediciones.py`); cada gráfica compara el tiempo medido con su T(n) teórico y muestra el cociente tiempo / T(n). Las razones voraz/óptimo se comparan con H(d). Los JSON quedan en `resultados/mediciones/` (con `indice.json` y la versión del código en cada uno) y el visor los dibuja sin matplotlib.

## Estructura del repositorio

```
README.md               # este archivo
COMANDOS.md             # todos los comandos y desde dónde se ejecutan
requirements.txt        # dependencias (solo pytest; el código usa la librería estándar)
run_all.py              # UN comando: todos los casos (Partes 1 y 2, Variantes 1, 2 y 3) y todas las mediciones
probar_aleatorios.py    # genera casos aleatorios y los prueba (llama a run_all.py)
context/                # enunciado, guías de entrega y reparto de tareas
docs/
  entregables/          #   lo que se entrega: «informe.docx» y «Manual técnico.docx» (de la misma versión)
  documentacion/        #   aportes de cada integrante y versiones anteriores (no se entregan)
src/
  registro_mediciones.py  # módulo de mediciones: mediana con semilla fija y un JSON por experimento
  aceleracion/          # Parte 1 (DP, fuerza bruta, lectura, traza), Variante 2 (variante2.py, lectura_variante2.py,
                        #   traza_variante2.py) y experimento_graficas.py (Parte 1 y V2)
  aceleracion/enfoques/ #   DP por valor y elección automática de tabla (no reemplazan a la DP base)
  auditoria/            # Parte 2 (voraz, fuerza bruta, lectura, traza), Variante 1 (ponderada.py, lectura_ponderada.py,
                        #   opciones.py, traza_ponderada.py), verificacion_exacta.py, experimento_graficas.py (Parte 2)
                        #   y experimento_graficas_variante1.py (V1)
  auditoria/enfoques/   #   enfoques sobre el voraz (esenciales, rareza, parejas; no reemplazan al voraz base)
  cadena_paralela/      # Variante 3: lectura del DAG, ruta más larga, exacto, heurística, traza, contraejemplos,
                        #   generador_dag.py y experimento_graficas.py
  generacion_casos/     # generador de casos aleatorios y su prueba vía run_all.py
frontend/               # visor local (Parte 1, Parte 2, V2, V3, gráficas y pruebas aleatorias); solo apoyo
casos/                  # casos de la profesora (SOLO LECTURA)
data/data-segunda-entrega/g3/  # datos de la segunda entrega, uno por variante (SOLO LECTURA)
resultados/             # evidencias oficiales (se regeneran completas con run_all.py)
  mediciones/           #   JSON de las gráficas (se vacían y reescriben)
pruebas/                # material del grupo (no son las evidencias oficiales)
  casos_propios/        #   pd/ (Parte 1), voraz/ (Parte 2), variante2/ y variante3/, cada uno con su README.md
  resultados_propios/   #   evidencias y figuras de apoyo de los casos propios
tests/                  # pruebas (DP vs fuerza bruta, voraz vs óptimo y H(d), variantes, run_all, visor)
```

Los algoritmos, la lectura de la entrada y la escritura de la traza están separados; las variantes reutilizan la DP, el voraz y la Variante 1 sin cambiarlos. Si un caso no encaja, se adapta solo la lectura.

## Casos y evidencias

| Carpeta | Qué trae | Partes que aplican |
| --- | --- | --- |
| `casos/entrada_G3_mochila_20_nodos.json` | Caso de la profesora (20 etapas, 12 categorías, B = 72, B conjunto = 100, flujo en cadena) | Todas |
| `data/data-segunda-entrega/g3/variante_1.json` | Auditoría ponderada (B = 0) | Partes 1 y 2, V1 y V3 |
| `data/data-segunda-entrega/g3/variante_2.json` | Solo presupuesto conjunto (B = 30) | Parte 2, V1 y V2 |
| `data/data-segunda-entrega/g3/variante_3.json` y `variante_4.json` | DAG sin cruces y con cruces | Todas salvo la V2 |
| `pruebas/casos_propios/variante2/`, `variante3/` | Casos propios de las Variantes 2 y 3 (bordes, a\* > B, voraz que no cabe, contraejemplos, ciclo) | Ver su README.md |

En `variante_3` y `variante_4` el flujo no es una cadena: la Parte 1 trata las etapas como si estuvieran en serie y su fila lleva el aviso «el flujo no es una cadena»; la duración que vale para esos casos es la de la Variante 3.

Para correr los casos propios de las variantes (en una carpeta aparte, nunca en `resultados/`):

```
python3 run_all.py --casos pruebas/casos_propios/variante2/ pruebas/casos_propios/variante3/ --salida pruebas/resultados_propios/variantes/ --sin-mediciones
```

`08_con_ciclo.json` está mal formado **a propósito** (el flujo tiene un ciclo): esa corrida termina con 1 error, que es el aviso esperado.

## Notación

n (etapas o interacciones), B (presupuesto), r (categorías de riesgo), t_i (duración), c_i (costo de acelerar), d_i (reducción), S_j (categorías cubiertas por j), a_j (costo de auditar j), A (etapas aceleradas), J (interacciones auditadas), **m (aristas del DAG)**, **q (opciones de auditoría contando las parciales)**, a\* (costo mínimo de auditoría), d (máximo |S_j|) y H(d).

## Limitaciones principales

- La DP es pseudo-polinomial: con B (o Σ d_i, en la DP por valor) muy grande la tabla no cabe; el programa lo dice en vez de fallar.
- El voraz y el voraz ponderado no siempre dan el óptimo (solo garantizan H(d)); el óptimo de referencia solo existe con n ≤ 12 o r ≤ 16.
- El exacto de la Variante 3 es exponencial y solo corre con n ≤ 20 (unos 2 s con n = 20); la heurística no tiene garantía.
- La lectura exige a_j > 0, así que un caso con auditoría de costo 0 no se puede escribir en el formato de la profesora (la Variante 2 sí lo admite al llamarla desde código; está probado en `tests/test_variante2.py`).
- Los tiempos dependen de la máquina; lo que se compara es la forma del crecimiento (el cociente tiempo / T(n)), no los segundos.
- Pendiente con la profesora: si la Variante 1 usa solo la variación completa o también la parcial (se miden las dos) y si la auditoría se pondera por costo o por la importancia de las categorías (se implementó el costo, que es lo que pide `Proyecto-2026B.md`).

## Criterios de evaluación del curso

| Componente | Peso |
| --- | --- |
| Formalización del problema | 10 % |
| Prueba de NP-dureza por reducción | 10 % |
| Deducción formal de la eficiencia del algoritmo exacto | 10 % |
| Algoritmo aproximado: diseño, eficiencia y cota | 15 % |
| Validación experimental | 10 % |
| Sustentación | 45 % |

## Referencias

- Chvátal, V. (1979). A greedy heuristic for the set-covering problem. *Mathematics of Operations Research*, 4(3), 233–235.
- De, P., Dunne, E. J., Ghosh, J. B. y Wells, C. E. (1997). Complexity of the discrete time-cost tradeoff problem for project networks. *Operations Research*, 45(2), 302–306.
- Johnson, D. S. (1974). Approximation algorithms for combinatorial problems. *Journal of Computer and System Sciences*, 9(3), 256–278.
- Karp, R. M. (1972). Reducibility among combinatorial problems. En R. E. Miller y J. W. Thatcher (Eds.), *Complexity of Computer Computations* (pp. 85–103). Plenum Press.
