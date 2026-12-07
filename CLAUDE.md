# Proyecto ADA 2026-B — Grupo 3 (Ruta crítica y auditoría)

Proyecto semestral de Análisis y Diseño de Algoritmos, Universidad de Caldas.
Equipo de 3 personas. Idioma de trabajo: **español** (código en inglés o español, pero comentarios, informe y manual en español).

## Fuentes y orden de prioridad (en `context/`)

Si dos fuentes se contradicen, manda la de mayor prioridad:

1. `Proyecto-2026B.md`: requisitos del proyecto, variantes, entregables y evaluación.
2. `Proyecto ADA Grupo 3 — Tareas por integrante (entrega final, v2).pdf`: reparto de tareas y decisiones de la entrega final.
3. `Proyecto_ADAG3.md`: enunciado completo. Léelo antes de tocar algoritmos o escribir pruebas formales (@context/Proyecto_ADAG3.md).
4. `Guia_Primera_Entrega_ADAG_2026B_Resumen.md` (también existe el .docx) y `Proyecto ADA Grupo 3 — Tareas por integrante (primera entrega).md`: de la primera entrega. Sirven de referencia en lo que no cambió; en el alcance mandan las fuentes anteriores.

Contradicción conocida y sin resolver: `Proyecto_ADAG3.md` pide ponderar la auditoría por la importancia de las categorías y `Proyecto-2026B.md` por el costo de auditoría. Se implementó el costo; falta confirmarlo con la profesora.

La documentación vive en `docs/`, con dos carpetas: `docs/entregables/` (lo que se entrega: `Entregable 2.5v.docx`, que es el informe, y `Manual técnico 2.5v.docx`, siempre de la misma versión; `Manual técnico.docx` es la versión anterior) y `docs/documentacion/` (documentos de apoyo de cada integrante, estudios y versiones anteriores; no se entregan).

## Qué es el proyecto

Dos problemas independientes, ambos NP-difíciles:

1. **Parte 1 — Aceleración de la cadena (Mochila 0/1).** n etapas en serie con duración t_i, costo de acelerar c_i y reducción d_i (0 ≤ d_i ≤ t_i). Presupuesto entero B. Maximizar Σ d_i de las etapas aceleradas con Σ c_i ≤ B. Duración final = Σ t_i − Σ d_i.
   - Exacto: programación dinámica, T(n, B) = O(n·B), **pseudo-polinomial**.
   - Reducción de NP-dureza: **desde Mochila 0/1** (c_i = w_i, d_i = v_i, t_i = v_i, B = W, L = Σv_i − V).
2. **Parte 2 — Cobertura mínima de auditoría (Set Cover).** n interacciones, r categorías de riesgo; cada interacción cubre un subconjunto. Minimizar cuántas se auditan para cubrir las r categorías.
   - Aproximado: voraz (elige la que cubre más categorías aún no cubiertas), garantía H(d) = 1 + 1/2 + … + 1/d ≤ ln r + 1 (Johnson 1974; Chvátal 1979).
   - Eficiencia del voraz: T(n, r) = O(n·r·min(n, r)). Es más ajustada que O(n·r²) y ambas son correctas; usar la ajustada y mencionar la otra.
   - Exacto (solo para verificar): fuerza bruta con n ≤ 12 y, para n mayor, el mínimo por subconjuntos de categorías con r ≤ 16 (`src/auditoria/base/verificacion_exacta.py`; coincide con la fuerza bruta donde las dos valen). Además de verificar en las Partes 1/2 y la Variante 1, la Variante 2 usa `optimo_de_referencia` como paso exacto para calcular a*; con q > 12 y r > 16 usa `ramificacion_poda.py` (exacto, exponencial en el peor caso, con límite de nodos).
   - Reducción de NP-dureza: **desde Cobertura de Vértices** (aristas = categorías, vértices = interacciones, mismo k).
   - Verificar factibilidad (la unión cubre las r categorías) en O(n·r) **antes** de correr cualquier algoritmo.

## Alcance de la ENTREGA FINAL (9 de diciembre de 2026)

La primera entrega (problema base y Variante 1) se conserva. Entregables: informe, repositorio, manual técnico y evidencias, **todo de la misma versión**.

- **Informe (un solo documento):** formalización de las dos partes y de las tres variantes (tamaño de la entrada, entrada, salida, restricciones, objetivo y versión de decisión), pruebas de NP-dureza por reducción, deducción de T(n) de cada algoritmo, cotas citadas y verificadas, y validación experimental que compare lo medido con lo teórico.
- **Variante 1 — auditoría ponderada por costo:** voraz de menor costo por categoría nueva; la cota H(d) se conserva (Chvátal 1979).
- **Variante 2 — presupuesto conjunto:** costo mínimo de auditoría a* y después la DP con B − a*; pérdida de ahorro si se audita con el voraz (que gasta hasta H(d)·a*). Si a* > B no hay solución.
- **Variante 3 — etapas en paralelo (DAG):** ruta más larga O(n + m), exacto O(2^n·(n + m)), heurística de mejor d_i/c_i en la ruta crítica O(n·(n + m)) sin garantía, y contraejemplo. NP-dureza desde la cadena; dureza fuerte citada (De et al., 1997).
- **Validación experimental:** semillas fijas, al menos 5 tamaños por algoritmo, mediana de 7 corridas y gráficas sin matplotlib. Los JSON van en `resultados/mediciones/` mediante `src/registro_mediciones.py`.
- **Repositorio y manual:** código, dependencias, README, instrucciones de ejecución, estructura, formatos de entrada/salida y limitaciones.
- **Casos de la profesora:** por caso, resultado, tiempo y traza (DP: decisiones y etapas; voraz: elección en cada paso y cobertura; variantes: lo mismo que corresponda).
- **Visor:** una página por cada parte y variante (`/ponderada` es la 1 y `/cruces` la 4) y las pruebas aleatorias con resultados de las cuatro variantes. Si cambia `src/` o `run_all.py`, regenerar `resultados/`.
- **Reparto:** la integrante 1 sigue en el grupo, pero ahora se encarga de unos talleres; el integrante 2 asumió lo que faltaba de su parte (2026-12-05).

**Formato de los casos:** llegó un ejemplo (`entrada_G3_mochila_20_nodos.json`) y se lee tal cual para las dos partes y la variante. Si los casos finales cambian, se adapta solo la lectura. `flujo` (aristas del DAG, V3) y `presupuesto_conjunto_aceleracion_y_auditoria` (V2) se leen; la `importancia` de las categorías se lee y se guarda, sin usar. Un caso que trae el presupuesto conjunto y no `presupuesto_aceleracion_B` es solo de la Variante 2 (más la Parte 2 y la Variante 1): la Parte 1 y la Variante 3 figuran como «no aplica».
**Datos de la segunda entrega:** `data/data-segunda-entrega/g3/` trae un archivo por variante (10 etapas; `LEEME.md` los describe): ponderada, presupuesto conjunto, paralelo sin cruces y paralelo con cruces. No traen el resultado esperado. Son de solo lectura.
**Variante 1, parcial y completa:** la profesora no ha confirmado cuál usar y ningún documento define «parcial», así que se miden **las dos versiones**: «solo completas» (un costo a_j por interacción, la definición de la variante y la versión principal, fila `variante1`) y «con parciales» (cada variación es una opción con su costo; extensión, fila `variante1_parcial`). La extensión se compara contra la versión principal del mismo caso.

## Estructura del repositorio (convención)

```
CLAUDE.md
README.md
requirements.txt
run_all.py            # corre los casos y genera evidencias (Parte 1, Parte 2 y Variantes 1 a 4)
context/              # enunciado, guías de entrega y reparto de tareas
src/aceleracion/      # lo que decide qué etapas acelerar, una carpeta por problema
  base/               #   Parte 1: DP, resolver, fuerza bruta, lectura, traza, experimento_graficas.py (Parte 1 y V2) y enfoques/ (DP por valor y elección automática; no reemplazan a aceleracion.py)
  variante2_presupuesto/ # Variante 2: variante2.py, lectura_variante2.py y traza_variante2.py
  variante3_paralelo/ #   Variante 3 (DAG): lectura, ruta más larga, exacto, heurística, traza, contraejemplos, generador_dag.py y experimento_graficas.py
  variante4_cruces/   #   Variante 4 (ramas que se cruzan): variante4.py (mochila sobre una sola ruta, medida en el flujo) y traza.py; reutiliza la lectura, el exacto y la heurística de la Variante 3
src/auditoria/        # lo que decide qué interacciones auditar
  base/               #   Parte 2: voraz, fuerza bruta, lectura, resolver, traza, verificacion_exacta.py (mínimo real por subconjuntos de categorías), ramificacion_poda.py (a* de la Variante 2 con instancias grandes), experimento_graficas.py y enfoques/ (aparte del voraz base; no reemplazan a auditoria.py)
  variante1_ponderada/ #  Variante 1: ponderada.py, opciones, lectura, resolver, traza y experimento_ponderada.py
src/generacion_casos/ # generador de casos aleatorios (formato JSON de la profesora), vaciado seguro de las carpetas temporales y prueba vía run_all.py
src/registro_ejecucion.py # resultados_*.txt, log_*.txt y zip de cada ejecución
src/registro_mediciones.py # guarda los JSON de mediciones con la versión del código y arma indice.json
frontend/             # visor local de apoyo (inicio, dos partes, cuatro variantes, gráficas y pruebas aleatorias); solo importa de src/aceleracion/, src/auditoria/ y src/generacion_casos/
casos/                # casos de la profesora (SOLO LECTURA)
data/                 # datos de prueba de la segunda entrega (SOLO LECTURA)
resultados/           # salida, tiempo y traza por caso (se regenera completo)
  mediciones/         #   JSON de mediciones por experimento (con indice.json); hoy los escriben los scripts experimento_graficas.py
pruebas/              # material del grupo: casos y evidencias propios y temporales (no confundir con casos/ y resultados/ de la entrega oficial)
  casos_propios/      #   casos propios fijos: pd/ (Parte 1) y voraz/ (Parte 2); se versionan
  casos_temporales/   #   casos aleatorios del visor o de probar_aleatorios.py (se vacía y reescribe en cada generación; en .gitignore)
  resultados_propios/ #   evidencias de los casos propios; se versionan
  resultados_temporales/ # evidencias de los casos temporales (se vacía y reescribe en cada prueba; en .gitignore)
probar_aleatorios.py  # genera casos aleatorios y los prueba desde la terminal (llama a run_all.py, no lo reemplaza)
ejecuciones/          # resultados y logs de lo ejecutado desde las páginas del visor (en .gitignore)
tests/                # pruebas (DP vs fuerza bruta, voraz vs óptimo y cota H(d))
```

## Reglas de código

- Python 3.8+. Preferir solo librería estándar; si se agrega una dependencia, registrarla en `requirements.txt`.
- **Reproducible:** semillas fijas en todo generador aleatorio. Mismo código + mismos casos = mismos resultados.
- **No editar la lógica de los algoritmos para adaptarlos a un caso.** Si un caso no encaja, se adapta la lectura de entrada, nunca el algoritmo.
- Medir tiempos con `time.perf_counter()`. Cada caso se identifica por nombre en la salida.
- Fuerza bruta solo para verificar, con n ≤ ~12. Con n mayor y r ≤ 16, el mínimo real se obtiene por subconjuntos de categorías (`verificacion_exacta.py`), también solo para verificar: no es un algoritmo de la entrega ni un enfoque del voraz.
- Separar siempre algoritmo, lectura de entrada y escritura de traza, para poder reutilizarlos en las variantes.
- **Costo de los algoritmos** (archivos de algoritmo, como `src/aceleracion/base/aceleracion.py`, `src/auditoria/base/auditoria.py`, `variante2.py` y los de `src/aceleracion/variante3_paralelo/`): sin comentarios de costo línea por línea. Al final de cada uno de esos archivos va un bloque corto con el costo de cada función (T(n, B) o T(n, r)) y **por qué** sale ese costo. Los demás archivos (lectura, traza, verificación) no llevan análisis de costo; `resolver.py` solo una nota breve. Son comentarios: no cambian la lógica.
- Notación única en todo el proyecto: n, B, r, t_i, c_i, d_i, S_j, a_j (costo de auditar j), A (etapas aceleradas), J (interacciones auditadas), m (aristas del DAG), q (opciones de auditoría contando las parciales).

## Comandos

```
python3 run_all.py --casos casos/ --salida resultados/    # todas las evidencias
python3 -m pytest tests/                                   # pruebas
python3 probar_aleatorios.py                               # genera casos aleatorios y los prueba (carpetas temporales)
python3 src/aceleracion/base/experimento_graficas.py            # mediciones y gráficas de la Parte 1 y la Variante 2
python3 src/auditoria/base/experimento_graficas.py              # gráficas de la Parte 2
python3 src/aceleracion/variante3_paralelo/experimento_graficas.py        # mediciones y gráficas de la Variante 3
python3 src/auditoria/variante1_ponderada/experimento_ponderada.py         # verificación, mediciones y gráficas de la Variante 1
python3 src/aceleracion/variante4_cruces/experimento_graficas.py           # mediciones y gráficas de la Variante 4
python3 run_all.py --casos casos/ --salida resultados/ --mediciones        # evidencias y todas las mediciones
```

Si un comando no existe todavía, créalo siguiendo esta convención en vez de inventar otra. **Excepción: `run_all.py`.** Lo creó el integrante 3; los demás integrantes no deben crear su propia versión. Debe cumplir esto:
- Usa solo las funciones públicas de cada parte: `src/aceleracion/base/` (`leer_instancia`, `resolver_caso`, `formatear_caso` y, para los enfoques, `enfoques/resolver_enfoques`: `resolver_enfoques_p1`, `formatear_solucion_p1`, `formatear_enfoques_p1`, `tabla_enfoques_p1`) y `src/auditoria/base/` (`leer_instancia`, `resolver_caso`, `formatear_resultado`; los enfoques del voraz con `enfoques/comparacion/resolver_enfoques`; la variante con `leer_opciones`, `resolver_caso_ponderado`, `depurar` y `formatear_opciones`). No reimplementa algoritmos ni lectura.
- Recibe `--casos` (una o varias carpetas de entrada, solo lectura; nombres de caso sin repetir) y `--salida` (directorio donde regenera **todo** `resultados/`). Opcionales: `--lista` (solo los casos nombrados en un archivo), `--partes parte1 parte2 variante variante2 variante3 variante4` (qué revisar; por defecto todo; `variante` es la 1) y `--sin-enfoques` (solo las soluciones base).
- Al terminar escribe en la carpeta de salida, por cada parte ejecutada, `resultados_<parte>_<fecha>.txt` (respuesta final y tiempo) y `log_<parte>_<fecha>.txt` (versión, comando, archivos leídos y el paso a paso de cada caso); si se ejecutó más de una parte, además `resultados_y_logs_<fecha>.zip` con las carpetas `resultados/` y `logs/`. La terminal imprime la carpeta y los nombres. En el visor, cada ejecución en la página de una parte o variante guarda esos dos archivos en `ejecuciones/<parte>_<fecha>/` (con una copia del caso en `entrada/`) y muestra la ruta en pantalla; en `/aleatorios` el zip se copia además a `ejecuciones/aleatorios_<fecha>/` (`src/registro_ejecucion.py`).
- Por caso escribe resultado, tiempo y traza, identificados por nombre de caso. Parte 1 y Parte 2 (y la variante ponderada) deben quedar en la misma versión.
- **Mide todos los enfoques, no solo la base.** Parte 1: la DP por presupuesto (base) y la DP por valor, cada una si cabe en memoria; si la base no cabe, el caso se resuelve solo por valor y la evidencia lo dice; si ninguna cabe, el mensaje es que la tabla es demasiado grande. Parte 2: las ocho combinaciones del voraz (base, esenciales, rareza, parejas y sus combinaciones; «todo junto» es la última). Los resultados quedan en `resumen.csv`, en los archivos `*_enfoques.txt` y en las tablas de `comparacion.md`, y se ven también en el visor (`/aleatorios`).
- **Variantes 2, 3 y 4:** la 2 corre si el caso trae el presupuesto conjunto (solo completas y, si hay parciales, con parciales); la 3, si trae `flujo`; la 4 reemplaza a la 3 cuando `parametros.variante` es `paralelo_con_cruces` (o si se pide `--partes variante4` sin `variante3`). Si el `flujo` no es una cadena, la fila de la Parte 1 lo advierte.
- **Casos de una sola parte:** si un caso no trae los datos de una parte (solo PD o solo voraz), esa parte figura como «no aplica» y no cuenta como error; un archivo mal formado o sin datos de ninguna parte sí da `ERROR`. Además de `resumen.csv` y `comparacion.md` (que empieza por el resumen) escribe `resumen_enfoques.json`, que usa el visor.
- `run_all.py` ya está en el repositorio. La lectura de la variante ponderada soporta el formato de la profesora (`variaciones_auditoria` con `completa` y `parcial`) y, como respaldo, `costo_auditoria` por etapa o `# costos:` en `.txt`.

## Cosas que el profesor revisa (no fallar)

- La reducción va **desde** el problema conocido **hacia** el nuestro, nunca al revés, y se prueban las dos direcciones (⇒ y ⇐) además del tiempo polinomial de la construcción.
- O(n·B) es pseudo-polinomial: B ocupa log₂B bits, así que es exponencial en el tamaño real de la entrada. No contradice la NP-dureza (es NP-difícil en sentido débil).
- Las cotas se **citan bien** (autor y año) y se **verifican** contra el óptimo por fuerza bruta en instancias pequeñas.
- No basta con "tardó X segundos": toda afirmación de eficiencia lleva su deducción de T(n).
- La sustentación vale 45 %: cada integrante debe poder explicar **ambas** reducciones sin notas, y sacar línea por línea el T(n) de cualquier función del proyecto.

## Cómo quiero que trabajes

- Antes de cambios grandes, propón un plan corto y espera confirmación.
- Un cambio, una prueba: después de tocar un algoritmo, corre las pruebas.
- Si el enunciado y la guía de entrega se contradicen, avisa en vez de elegir en silencio. Para la entrega final manda el orden de prioridad de la sección de fuentes.
- No modifiques `casos/`. No borres `resultados/` sin regenerarlos completos.
- Explica las decisiones en español sencillo; el equipo tiene que poder defenderlas en la sustentación.
