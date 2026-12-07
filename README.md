# Proyecto ADA 2026-B — Ruta crítica y auditoría (Grupo 3)

Proyecto semestral de Análisis y Diseño de Algoritmos, Universidad de Caldas.

El proyecto estudia dos problemas de optimización NP-difíciles que aparecen en un mismo escenario: un flujo de trabajo que procesa cada solicitud a través de una cadena de etapas y que, además, debe decidir qué solicitudes auditar. Para cada problema se pide formalizarlo, demostrar su dificultad, resolverlo y justificar con rigor qué tan eficiente es la solución.

## Escenario

Un flujo de trabajo procesa cada solicitud a través de una cadena de $n$ etapas en serie. Cada etapa $i$ dura normalmente $t_i$ y puede acelerarse a un costo $c_i$, lo que reduce su duración en $d_i$. Se dispone de un presupuesto $B$ para acelerar. Por separado, cada solicitud puede requerir una revisión de cumplimiento normativo; auditarlas todas es demasiado costoso, así que solo se audita un subconjunto.

## Los dos problemas

### Parte 1 — Aceleración óptima de la cadena (Mochila 0/1)

- **Entrada:** $n$ etapas con $t_i$, $c_i$, $d_i$ (con $0 \le d_i \le t_i$) y un presupuesto entero $B$.
- **Objetivo:** elegir el conjunto $A$ de etapas a acelerar con $\sum_{i \in A} c_i \le B$ que maximice $\sum_{i \in A} d_i$. La duración final de la cadena es $\sum t_i - \sum_{i \in A} d_i$.
- **Algoritmo exacto:** programación dinámica con la recurrencia $DP[i][b] = \max(DP[i-1][b],\ DP[i-1][b-c_i] + d_i)$ si $c_i \le b$.
- **Eficiencia:** $T(n, B) = O(n \cdot B)$. Es **pseudo-polinomial**: $B$ ocupa $\log_2 B$ bits, por lo que el costo es exponencial en el tamaño real de la entrada. Esto no contradice la NP-dureza (es NP-difícil en sentido débil).
- **NP-dureza:** reducción **desde** Mochila 0/1 (peso $w_i = c_i$, valor $v_i = d_i = t_i$, capacidad $W = B$).

### Parte 2 — Cobertura mínima de auditoría (Set Cover)

- **Entrada:** $n$ interacciones candidatas y $r$ categorías de riesgo; cada interacción $j$ cubre un subconjunto $S_j$ de categorías.
- **Objetivo:** elegir el menor conjunto $J$ de interacciones a auditar tal que la unión de sus $S_j$ cubra las $r$ categorías.
- **Factibilidad:** antes de correr cualquier algoritmo se verifica en $O(n \cdot r)$ que la unión de todos los $S_j$ cubre las $r$ categorías.
- **Algoritmo aproximado (voraz):** en cada paso elige la interacción que cubre más categorías aún sin cubrir.
- **Garantía de aproximación:** el voraz usa a lo sumo $H(d) = 1 + \tfrac12 + \dots + \tfrac1d \le \ln r + 1$ veces el óptimo, con $d = \max_j |S_j|$ (Johnson, 1974; Chvátal, 1979).
- **Eficiencia del voraz:** $T(n, r) = O(n \cdot r \cdot \min(n, r))$, que es más ajustada que la cota $O(n \cdot r^2)$; ambas son correctas.
- **Algoritmo exacto (solo para verificar):** fuerza bruta, con $n$ pequeño (≈ 12 o menos).
- **NP-dureza:** reducción **desde** Cobertura de Vértices (aristas = categorías, vértices = interacciones, mismo $k$).

## Alcance de la primera entrega

| Entregable | Contenido |
| --- | --- |
| Informe | Formalización de ambas partes (tamaño de entrada, entrada, salida, objetivo y restricciones) y prueba formal de NP-dureza por reducción polinomial, en ambas direcciones (⇒ y ⇐) más el tiempo polinomial de la construcción. |
| Repositorio | Código del problema base, dependencias, este README e instrucciones de ejecución. |
| Manual técnico | Algoritmos, estructura del código, formatos de entrada y salida, pasos de ejecución y limitaciones. |
| Evidencias | Por cada caso proporcionado por la profesora: resultado, tiempo y traza. |

**Traza Parte 1:** decisiones y estados de la DP, etapas aceleradas y costos.
**Traza Parte 2:** elección del voraz en cada paso y cobertura final.

Por ser un grupo de tres integrantes se implementa además la **variante de auditoría ponderada por costo**: cubrir todas las categorías con costo total mínimo, donde el voraz elige la interacción de menor costo $a_j$ por categoría nueva cubierta. La cota $H(d)$ se conserva (Chvátal, 1979).

**Entregas posteriores (fuera de esta versión):** presupuesto conjunto de ambas partes, etapas en paralelo (grafo acíclico dirigido, ruta más larga en $O(n + m)$) y validación experimental con gráficas de crecimiento.

## Estructura del repositorio

```
README.md
COMANDOS.md             # comandos del proyecto y desde dónde se ejecutan
requirements.txt        # dependencias (solo pytest; el código usa la librería estándar)
context/                # guía de entrega, enunciado y reparto de tareas
docs/                   # documentación del proyecto
  entregables/          #   lo que se entrega: «informe.docx» (informe único) y «Manual técnico.docx» (manual único)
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
resultados/             # evidencias de la entrega: resultado, tiempo y traza por caso (se regenera con run_all.py)
pruebas/                # material del grupo: casos_propios/ (pd y voraz) y resultados_propios/ (se versionan); casos_temporales/ y resultados_temporales/ (en .gitignore)
probar_aleatorios.py    # genera casos aleatorios y los prueba desde la terminal
run_all.py              # corre todos los casos y mide todos los enfoques
tests/                  # pruebas
```

Los algoritmos, la lectura de la entrada y la escritura de la traza están separados para poder reutilizarlos en las variantes. Los enfoques de `src/auditoria/base/enfoques/` **no reemplazan** al voraz base de `src/auditoria/`.

## Estado actual

- Implementado (Parte 2): voraz base, verificación de factibilidad, fuerza bruta, cota $H(d)$, resolución de un caso y escritura de traza, con la lectura de casos aislada en `src/auditoria/base/lectura.py` (formatos `.json` del ejemplo de la profesora y `.txt` provisional); con sus pruebas.
- Implementado (Parte 1): DP con validación de la entrada, resolución de un caso con tiempo y comprobación contra fuerza bruta (n ≤ 12), lectura del JSON de la profesora y traza de la DP, en `src/aceleracion/base/`. La guía de cada archivo está en la sección 2 del manual técnico.
- Implementado (variante 1, auditoría ponderada por costo): voraz ponderado, lectura de los costos y traza, en `src/auditoria/variante1_ponderada/`. Lee el formato de la profesora (`variaciones_auditoria`: cada etapa trae una opción `completa` y, en algunas, una `parcial` con su costo y los riesgos que cubre) y, como respaldo, `costo_auditoria` por etapa o `# costos:` en `.txt`. Como la profesora no ha confirmado si usar solo `completa` o también `parcial`, **se miden las dos versiones**: «solo completas» (un costo a_j por interacción; la versión principal) y «con parciales» (cada variación es una opción con su costo; el voraz corre sin cambios sobre la lista de opciones y, si elige la parcial y la completa de la misma interacción, el resultado se depura para no pagar dos veces). `src/auditoria/variante1_ponderada/experimento_ponderada.py` verifica la cota H(d) y los tiempos de la variante (con semilla 2026 y 1000 instancias por familia: óptimo en 2030 de 3000, peor razón 1,909, ninguna por encima de H(d)).
- Implementado (mínimo real): `src/auditoria/base/verificacion_exacta.py` calcula el mínimo real por subconjuntos de categorías cuando n > 12 y r ≤ 16 (la fuerza bruta solo llega a n ≤ 12), así que el ejemplo de la profesora (n = 20, r = 12) ya tiene mínimo real: 4 interacciones en la Parte 2 y costo 26 en la variante solo completas, 27 contra el mínimo 26. Solo sirve para verificar y coincide con la fuerza bruta donde las dos valen.
- Implementado (casos y evidencias): `run_all.py` corre las dos partes y las cuatro variantes sobre cualquier carpeta de casos y **mide todos los enfoques**: en la Parte 1, la DP por presupuesto y la DP por valor (si la base no cabe en memoria, el caso se resuelve solo por valor; si ninguna cabe, se informa que la tabla es demasiado grande); en la Parte 2, las ocho combinaciones del voraz. Escribe resultado, tiempo y traza por caso, `resumen.csv` y `comparacion.md` con las tablas comparativas. `run_all.py --partes` permite revisar solo la Parte 1, la Parte 2 o la variante (y `--sin-enfoques` deja solo las soluciones base); el visor de auditoría tiene una vista de la variante ponderada paso a paso. `probar_aleatorios.py` genera casos aleatorios y los prueba desde la terminal; el visor hace lo mismo en `/aleatorios`, permite subir casos propios (un archivo con las dos partes, como el ejemplo de la profesora; si trae una sola, se analiza esa y la otra figura como «no aplica») y tiene los modos «solo Parte 1» y «solo Parte 2», en memoria, para correr muchos más casos (hasta 9.000 y más en el voraz).
- Implementado (estudio adicional de la Parte 2): cuatro enfoques sobre el voraz (esenciales, parejas, rareza y todo junto), su comparación contra el óptimo y el visor `frontend/`.
- Implementado (entrega): `requirements.txt`; evidencias del caso de la profesora (`casos/entrada_G3_mochila_20_nodos.json`) en `resultados/`, generadas con `python3 run_all.py --casos casos/ --salida resultados/` (ver `resultados/README.md`).
- Documentación: en `docs/entregables/` están `informe.docx` (informe único: formalización y reducción de la Parte 1, la Parte 2 y la variante 1, resultados del caso de la profesora y, como anexo, el estudio de enfoques sobre el voraz) y `Manual técnico.docx` (manual único); son los que se entregan y deben corresponder a la misma versión del código. En `docs/documentacion/` quedan los aportes de cada integrante, el estudio completo de los enfoques del voraz y las versiones anteriores del manual.
- Pendiente: confirmar con la profesora si la variante 1 debe usar solo la variación `completa` o también la `parcial` (hoy se miden las dos), y si llegan más casos, copiarlos en `casos/` y regenerar `resultados/`.

## Ejecución

Requiere Python 3.8 o superior. El código usa solo la librería estándar; las pruebas requieren `pytest`.

```
pip install -r requirements.txt                                           # dependencias (solo pytest)
python3 run_all.py --casos casos/ --salida resultados/                    # evidencias de la entrega (casos de la profesora)
python3 -m pytest tests/                                                  # pruebas
python3 run_all.py --casos RUTA_DE_CASOS --salida RUTA_DE_SALIDA          # todas las evidencias (cualquier carpeta de casos)
python3 probar_aleatorios.py                                              # casos aleatorios + prueba inmediata (pruebas/casos_temporales/ y pruebas/resultados_temporales/)
python3 frontend/servidor.py                                              # visor local (abre el navegador)
python3 src/auditoria/base/enfoques/comparacion/experimento.py --instancias 3000         # experimento de comparación de enfoques (unos 20 s)
```

Todos los comandos y desde dónde se ejecutan están en `COMANDOS.md`. Los tiempos se miden con `time.perf_counter()` y todo generador aleatorio usa semilla fija, de modo que el mismo código con los mismos casos produce los mismos resultados.

## Notación

$n$ (etapas o interacciones), $B$ (presupuesto), $r$ (categorías de riesgo), $t_i$ (duración), $c_i$ (costo de acelerar), $d_i$ (reducción), $S_j$ (categorías cubiertas por $j$), $a_j$ (costo de auditar $j$), $A$ (etapas aceleradas), $J$ (interacciones auditadas).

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
