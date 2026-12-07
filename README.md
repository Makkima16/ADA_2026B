# Proyecto ADA 2026-B — Ruta crítica y auditoría (Grupo 3)

Proyecto semestral de Análisis y Diseño de Algoritmos, Universidad de Caldas.

El proyecto estudia dos problemas de optimización NP-difíciles que aparecen en un mismo escenario: un flujo de trabajo que procesa cada solicitud a través de una cadena de etapas y que, además, debe decidir qué solicitudes auditar. Para cada problema se pide formalizarlo, demostrar su dificultad, resolverlo y justificar con rigor qué tan eficiente es la solución.

## Escenario

Un flujo de trabajo procesa cada solicitud a través de una cadena de $n$ etapas en serie. Cada etapa $i$ dura normalmente $t_i$ y puede acelerarse a un costo $c_i$, lo que reduce su duración en $d_i$. Se dispone de un presupuesto $B$ para acelerar. Por separado, cada solicitud puede requerir una revisión de cumplimiento normativo; auditarlas todas es demasiado costoso, así que solo se audita un subconjunto.

## Los dos problemas base

### Parte 1 — Aceleración óptima de la cadena (Mochila 0/1)

- **Entrada:** $n$ etapas con $t_i$, $c_i$, $d_i$ (con $0 \le d_i \le t_i$) y un presupuesto entero $B$.
- **Objetivo:** elegir el conjunto $A$ de etapas a acelerar con $\sum_{i \in A} c_i \le B$ que maximice $\sum_{i \in A} d_i$. La duración final de la cadena es $\sum t_i - \sum_{i \in A} d_i$.
- **Algoritmo exacto:** programación dinámica con la recurrencia $DP[i][b] = \max(DP[i-1][b],\ DP[i-1][b-c_i] + d_i)$ si $c_i \le b$.
- **Eficiencia:** $T(n, B) = O(n \cdot B)$. Es **pseudo-polinomial**: $B$ ocupa $\log_2 B$ bits, por lo que el costo es exponencial en el tamaño real de la entrada. Esto no contradice la NP-dureza (es NP-difícil en sentido débil).
- **NP-dureza:** reducción **desde** Mochila 0/1 ($c_i = w_i$, $d_i = t_i = v_i$, $B = W$, $L = \sum v_i - V$).

### Parte 2 — Cobertura mínima de auditoría (Set Cover)

- **Entrada:** $n$ interacciones candidatas y $r$ categorías de riesgo; cada interacción $j$ cubre un subconjunto $S_j$ de categorías.
- **Objetivo:** elegir el menor conjunto $J$ de interacciones a auditar tal que la unión de sus $S_j$ cubra las $r$ categorías.
- **Factibilidad:** antes de correr cualquier algoritmo se verifica en $O(n \cdot r)$ que la unión de todos los $S_j$ cubre las $r$ categorías.
- **Algoritmo aproximado (voraz):** en cada paso elige la interacción que cubre más categorías aún sin cubrir.
- **Garantía de aproximación:** el voraz usa a lo sumo $H(d) = 1 + \tfrac12 + \dots + \tfrac1d \le \ln r + 1$ veces el óptimo, con $d = \max_j |S_j|$ (Johnson, 1974; Chvátal, 1979).
- **Eficiencia del voraz:** $T(n, r) = O(n \cdot r \cdot \min(n, r))$, que es más ajustada que la cota $O(n \cdot r^2)$; ambas son correctas.
- **Algoritmo exacto (solo para verificar):** fuerza bruta, con $n$ pequeño (≈ 12 o menos).
- **NP-dureza:** reducción **desde** Cobertura de Vértices (aristas = categorías, vértices = interacciones, mismo $k$).

## Variantes

| Variante | Qué cambia | Cómo se resuelve |
| --- | --- | --- |
| 1. Auditoría ponderada por costo | Cada interacción cuesta $a_j$; se minimiza el costo total | Voraz de menor costo por categoría nueva; conserva la cota $H(d)$ (Chvátal, 1979). $O(n \cdot r \cdot \min(n, r))$ |
| 2. Presupuesto conjunto | Un solo $B$ paga la auditoría y la aceleración | Costo mínimo de auditoría $a^*$ (exacto) y después la DP con $B - a^*$; se reporta cuánto ahorro se pierde si audita el voraz |
| 3. Etapas en paralelo | El flujo es un grafo acíclico dirigido; la duración es la ruta más larga | Ruta más larga $O(n + m)$, exacto $O(2^n (n + m))$ y heurística $O(n (n + m))$ **sin garantía** |
| 4. Ramas que se cruzan | El mismo problema cuando las etapas pertenecen a varias rutas | Exacto y heurística de la Variante 3, y la mochila sobre una sola ruta para mostrar por qué no basta |

Desempate de la heurística (Variantes 3 y 4): mayor $d_i / c_i$; si empatan, mayor $d_i$ y después menor índice. Si hay varias rutas críticas se toma la lexicográficamente menor.

## Entregables

| Entregable | Dónde está |
| --- | --- |
| Informe | `docs/entregables/Entregable 2.5v.docx` |
| Manual técnico | `docs/entregables/Manual técnico 2.5v.docx` |
| Repositorio | Este repositorio |
| Evidencias (resultado, tiempo y traza por caso) | `resultados/` (ver `resultados/README.md`) |

## Estructura del repositorio

```
README.md
COMANDOS.md             # comandos del proyecto y desde dónde se ejecutan
requirements.txt        # dependencias (solo pytest; el código usa la librería estándar)
context/                # guía de entrega, enunciado y reparto de tareas
docs/                   # documentación del proyecto
  entregables/          #   lo que se entrega: «Entregable 2.5v.docx» (informe) y «Manual técnico 2.5v.docx»
  documentacion/        #   documentos de apoyo de cada integrante, estudio de enfoques y versiones anteriores (no se entregan)
src/aceleracion/
  base/                   # Parte 1: DP, resolver de un caso (tiempo y verificación), fuerza bruta, lectura (.json), traza, gráficas y enfoques/ (DP por valor)
  variante2_presupuesto/  # Variante 2: presupuesto conjunto de auditoría y aceleración
  variante3_paralelo/     # Variante 3: etapas en paralelo (ruta más larga, exacto, heurística y traza)
  variante4_cruces/       # Variante 4: ramas que se cruzan (usa la Variante 3 y la DP de la Parte 1)
src/auditoria/
  base/                   # Parte 2: voraz, lectura, resolución, traza, verificación exacta, gráficas y enfoques/ (aparte del voraz base)
  variante1_ponderada/    # Variante 1: auditoría ponderada por costo
src/generacion_casos/   # generador de casos aleatorios, carpetas temporales y prueba vía run_all.py
frontend/               # visor local para ver paso a paso cómo resuelve cada método un caso, y probar casos aleatorios o propios (herramienta de apoyo)
casos/                  # casos de la profesora (solo lectura)
data/                   # datos de prueba de la segunda entrega (solo lectura)
resultados/             # evidencias de la entrega: resultado, tiempo y traza por caso (se regenera con run_all.py)
pruebas/                # material del grupo: casos_propios/ (pd, voraz, variante3 y variante4) y resultados_propios/ (se versionan); casos_temporales/ y resultados_temporales/ (en .gitignore)
probar_aleatorios.py    # genera casos aleatorios y los prueba desde la terminal
run_all.py              # corre todos los casos y mide todos los enfoques
tests/                  # pruebas
```

Los algoritmos, la lectura de la entrada y la escritura de la traza están separados para poder reutilizarlos en las variantes. Los enfoques de `src/auditoria/base/enfoques/` **no reemplazan** al voraz base de `src/auditoria/base/auditoria.py`.

## Ejecución

Requiere Python 3.8 o superior. El código usa solo la librería estándar; las pruebas requieren `pytest`. Todos los comandos se ejecutan desde la raíz del proyecto.

```
pip install -r requirements.txt                                            # dependencias (solo pytest)
python3 -m pytest tests/                                                   # pruebas
python3 run_all.py --casos casos/ --salida resultados/ --mediciones        # evidencias de casos/ y todas las mediciones
python3 run_all.py --casos data/data-segunda-entrega/g3 --salida resultados/segunda_entrega
python3 run_all.py --casos RUTA_DE_CASOS --salida RUTA_DE_SALIDA           # cualquier carpeta de casos
python3 probar_aleatorios.py                                               # casos aleatorios en carpetas temporales
python3 frontend/servidor.py                                               # visor local (abre el navegador)
```

`run_all.py` admite `--partes parte1 parte2 variante variante2 variante3 variante4` (por defecto, todas) y `--sin-enfoques`. `--casos` acepta varias carpetas a la vez (los nombres de los casos no se pueden repetir).

**Resultados y logs.** Al terminar escribe en la carpeta de salida, por cada parte ejecutada, `resultados_<parte>_<fecha>.txt` (respuesta final y tiempo) y `log_<parte>_<fecha>.txt` (versión, comando, archivos leídos y el paso a paso de cada caso); si se ejecutó más de una parte, además `resultados_y_logs_<fecha>.zip` con las carpetas `resultados/` y `logs/`. La terminal imprime la carpeta y los nombres. En el visor, cada ejecución en la página de una parte o variante guarda esos dos archivos en `ejecuciones/<parte>_<fecha>/` (con una copia del caso en `entrada/`) y muestra la ruta en pantalla. En la página de pruebas aleatorias, el zip queda en `pruebas/resultados_temporales/` y se copia a `ejecuciones/aleatorios_<fecha>/`. Para correr datos nuevos sin pisar las evidencias, usar otra salida:

```
python3 run_all.py --casos CARPETA_CON_LOS_DATOS --salida salida_prueba/
```

## Casos de control

| Pieza | Comando | Evidencia |
| --- | --- | --- |
| Variante 1, auditoría ponderada | `python3 run_all.py --casos data/data-segunda-entrega/g3 --salida resultados/segunda_entrega` | `variante_1_variante1.txt`: costo 14 (mínimo 13) |
| Variante 2, presupuesto conjunto | el mismo comando | `variante_2_variante2.txt`: $a^* = 7$, ahorro 31, pérdida 4 con el voraz |
| Variante 3, sin cruces (dato de prueba) | el mismo comando | `variante_3_variante3.txt`: óptimo 48, heurística 57 |
| Variante 4, con cruces (dato de prueba) | el mismo comando | `variante_4_variante4.txt`: óptimo 49, heurística 52 |
| Variante 3, aristas de la guía ($B = 4$) | `python3 run_all.py --casos pruebas/casos_propios/variante3 --salida pruebas/resultados_propios/variante3` | `simulado_sin_cruce_variante3.txt`: óptimo 37, heurística 42 |
| Variante 4, aristas de la guía ($B = 7$) | `python3 run_all.py --casos pruebas/casos_propios/variante4 --salida pruebas/resultados_propios/variante4` | `simulado_cruces_variante4.txt`: óptimo 16, heurística 22, la mochila sobre una ruta promete 12 y el flujo dura 30 |

Las mismas dos carpetas tienen además un segundo caso con valores propios que reproducen las cifras de la guía (no son los datos oficiales):

| Caso | Evidencia | Resultado |
| --- | --- | --- |
| `guia_sin_cruce_valores_propios` | `guia_sin_cruce_valores_propios_variante3.txt` | óptimo {C} 28, heurística {B} 35 |
| `guia_cruces_valores_propios` | `guia_cruces_valores_propios_variante4.txt` | óptimo {A, E, F} 15, heurística {B, F} 22, la mochila sobre A → C → E → F promete 14 y el flujo dura 20 |

Los dos casos con las aristas de la guía usan valores de $t_i$, $c_i$ y $d_i$ propios, porque el resumen de la guía no los incluye; por eso sus resultados no son los del caso de control oficial.

## Pendiente por confirmar

- Si la Variante 1 debe usar solo la variación `completa` o también la `parcial` (se miden las dos).
- Los valores de los casos de control de las Variantes 3 y 4. Cuando lleguen más casos, se copian en `casos/` y se regenera `resultados/`.

## Notación

$n$ (etapas o interacciones), $B$ (presupuesto), $r$ (categorías de riesgo), $t_i$ (duración), $c_i$ (costo de acelerar), $d_i$ (reducción), $S_j$ (categorías cubiertas por $j$), $a_j$ (costo de auditar $j$), $A$ (etapas aceleradas), $J$ (interacciones auditadas), $m$ (aristas del grafo), $q$ (opciones de auditoría, contando las parciales).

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

- Karp, R. M. (1972). Reducibility among combinatorial problems. En R. E. Miller y J. W. Thatcher (Eds.), *Complexity of Computer Computations* (pp. 85–103). Plenum Press.
- Johnson, D. S. (1974). Approximation algorithms for combinatorial problems. *Journal of Computer and System Sciences*, 9(3), 256–278.
- Chvátal, V. (1979). A greedy heuristic for the set-covering problem. *Mathematics of Operations Research*, 4(3), 233–235.
- De, P., Dunne, E. J., Ghosh, J. B., & Wells, C. E. (1997). Complexity of the discrete time-cost tradeoff problem for project networks. *Operations Research*, 45(2), 302–306.
- Kahn, A. B. (1962). Topological sorting of large networks. *Communications of the ACM*, 5(11), 558–562.
