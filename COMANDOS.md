# Comandos del proyecto

> Documento vivo: se agrega una fila cada vez que el proyecto suma un comando nuevo.
> Última actualización: 2026-12-07 (corrida y prueba de las reglas de la sustentación individual); antes, 2026-12-07 (casos con valores propios que reproducen las cifras de la guía en las carpetas de las Variantes 3 y 4); antes, 2026-12-07 2026-12-07 (el experimento de la Parte 1 y la V2 mide además el tiempo de la Variante 2); antes, 2026-12-06 (resultados y logs de cada ejecución; se quitó `/resultados` del visor y las opciones `--sin-visor` y `--puerto` de run_all); antes, 2026-12-06 (páginas `/ponderada` y `/cruces` del visor; `probar_aleatorios.py --flujo`; run_all acepta varias carpetas y abre el visor al terminar; mediciones de las Variantes 1 y 4 y de la Parte 2; casos simulados de las Variantes 3 y 4; run_all con las Variantes 2, 3 y 4; rutas nuevas tras reorganizar el código por base y variantes); antes, 2026-12-05 (gráficas de la Variante 3 y sus pruebas); antes, 2026-12-05 (gráficas de la Parte 1 y la Variante 2, del integrante 1, y sus pruebas); antes, 2026-12-02 (gráficas de la Parte 2 con `experimento_graficas.py` y conversión a PNG; validación del informe con LibreOffice y pdftotext); antes, 2026-11-28: pruebas, contraejemplos y visor de la Variante 3; antes, 2026-11-06: (`run_all.py --partes` y `--sin-enfoques`; vista de la variante ponderada paso a paso en `/auditoria`).
> Salvo que se indique otra cosa, todos los comandos se ejecutan **desde la raíz del proyecto** (la carpeta que contiene `README.md`).

## Entorno virtual

| Comando | Ruta desde donde se ejecuta | Para qué sirve |
| --- | --- | --- |
| `python3 -m venv .venv` | Raíz | Crea el entorno virtual (solo una vez). |
| `source .venv/bin/activate` | Raíz | Activa el entorno virtual en la terminal actual. |
| `deactivate` | Cualquiera, con el venv activo | Sale del entorno virtual. |
| `pip install -r requirements.txt` | Raíz, con el venv activo | Instala las dependencias (solo `pytest`; el código usa la librería estándar). |

## Pruebas

| Comando | Ruta desde donde se ejecuta | Para qué sirve |
| --- | --- | --- |
| `python3 -m pytest tests/` | Raíz, con el venv activo | Corre las pruebas (voraz contra fuerza bruta y cota H(d), traza, factibilidad). Requiere pytest instalado. |
| `python3 -m pytest tests/test_cadena_paralela.py` | Raíz, con el venv activo | Pruebas de la Variante 3: lectura del DAG, detección de ciclos, ruta más larga, exacto, heurística y traza (contra referencias independientes con semilla fija y contra la DP de la Parte 1 en cadenas). |

## Variante 3: etapas en paralelo (`src/aceleracion/variante3_paralelo/`)

| Comando | Desde | Para qué |
| --- | --- | --- |
| `python3 src/aceleracion/variante3_paralelo/contraejemplo.py [--intentos N] [--semilla S]` | Raíz | Busca instancias pequeñas (n ≤ 8) donde la heurística no llega al óptimo y muestra resultado y traza: una cualquiera y una con ramas paralelas. Por defecto semilla 2026 y 20 000 intentos por n; tarda ≈ 1,5 s. |
| `python3 frontend/servidor.py` y abrir `http://127.0.0.1:8765/paralelo` | Raíz | Visor de la Variante 3: grafo, heurística paso a paso y comparación con el exacto. |
| `python3 frontend/servidor.py` y abrir `http://127.0.0.1:8765/cruces` | Raíz | Visor de la Variante 4: grafo con cruces, tabla de rutas y comparación entre mirar una sola ruta, la heurística y el óptimo. |
| `python3 frontend/servidor.py` y abrir `http://127.0.0.1:8765/ponderada` | Raíz | Visor de la Variante 1: voraz ponderado paso a paso, solo completas y con parciales. |
| `python3 -m pytest tests/test_frontend_paralelo.py` | Raíz, con el venv activo | Pruebas de la página y las rutas de la Variante 3. |

## Resolver un caso con el voraz de la entrega

No hay un comando de terminal propio para esto todavía (ver "Pendiente"). Se hace desde Python, en la raíz:

```
python3 -c "
import sys; sys.path.insert(0, 'src')
from auditoria.base.lectura import leer_instancia
from auditoria.base.resolver import resolver_caso
from auditoria.base.traza import formatear_resultado
print(formatear_resultado(resolver_caso(leer_instancia('ruta/al/caso.json'))))   # también acepta .txt
"
```

Imprime la traza de elecciones, la cobertura final, el tiempo y, si n ≤ 12, el óptimo por fuerza bruta. El visor (más abajo) hace lo mismo con una interfaz.

## Correr todos los casos y generar evidencias (`run_all.py`)

| Comando | Ruta desde donde se ejecuta | Para qué sirve |
| --- | --- | --- |
| `python3 run_all.py --casos CARPETA_1 CARPETA_2 --salida RUTA_DE_SALIDA` | Raíz | Igual que el comando siguiente con varias carpetas de casos (los nombres no se pueden repetir). |
| `python3 run_all.py --casos RUTA_DE_LOS_DATOS --salida salida_prueba/ [--partes variante2]` | Raíz | Para entregar resultados y logs de unos datos nuevos sin pisar `resultados/`. Al terminar escribe en la carpeta de salida, por cada parte ejecutada, `resultados_<parte>_<fecha>.txt` (respuesta final y tiempo) y `log_<parte>_<fecha>.txt` (versión, comando, archivos leídos y el paso a paso de cada caso); si se ejecutó más de una parte, además `resultados_y_logs_<fecha>.zip` con las carpetas `resultados/` y `logs/`. La terminal imprime la carpeta y los nombres. |
| `python3 run_all.py --casos RUTA_DE_CASOS --salida RUTA_DE_SALIDA` | Raíz | Corre sobre cada caso de `--casos` (cualquier carpeta, dentro o fuera del proyecto) la Parte 1 (DP por presupuesto y DP por valor; si la base no cabe, solo por valor; si ninguna cabe, error con el mensaje de tabla demasiado grande), la Parte 2 (voraz base y las ocho combinaciones de enfoques) y la variante ponderada en dos versiones (solo completas, que es `variante1`, y con las variaciones parcial y completa, `variante1_parcial`), y regenera `--salida`: resultado, tiempo y traza por caso, `*_enfoques.txt`, `resumen.csv`, `comparacion.md` (con las tablas de enfoques) y `version.txt`. Un caso que no trae los datos de una parte (solo PD o solo voraz) se analiza con la otra y la parte que falta figura como «no aplica» (no es un error). Además de `comparacion.md` (que empieza por el resumen) escribe `resumen_enfoques.json`. Con `--partes parte1 parte2 variante` (una o varias) revisa solo esas partes (por defecto, las tres; `parte2` incluye el voraz base y sus ocho enfoques) y con `--sin-enfoques` no corre los enfoques: de la Parte 1 solo la solución del caso, sin el detalle de las dos tablas, y de la Parte 2 solo el voraz base. Por ejemplo, `--partes variante` revisa únicamente la variante ponderada (en sus dos versiones). Con `--lista ARCHIVO` corre solo los casos cuyos nombres están en el archivo (uno por línea, sin extensión; `#` comenta). Con `--sin-tabla` no imprime la tabla en la terminal. Lo que no aplica a un caso deja su fila en `resumen.csv` pero no crea archivo de traza. Ejemplos: `python3 run_all.py --casos casos/ --salida resultados/` (casos de la profesora) y `python3 run_all.py --casos pruebas/casos_propios/pd --lista pruebas/casos_propios/pd/resultados_propios.txt --salida pruebas/resultados_propios/pd` y `python3 run_all.py --casos pruebas/casos_propios/voraz --salida pruebas/resultados_propios/voraz` (los 20 casos de cada carpeta que quedan en `pruebas/resultados_propios/`, ver su `README.md`). Pruebas en `tests/test_run_all.py` y `tests/test_enfoques_resolver.py`. |
| `python3 probar_aleatorios.py [--cantidad N] [--semilla S] [--n-min A --n-max B] [--r-min A --r-max B] [--densidades ralo medio denso] [--flujo mezclados|sin_cruces|con_cruces] [--fijo [--malla]] [--solo-generar]` | Raíz | Genera casos aleatorios en el formato JSON de la profesora (por defecto 20, con n de 8 a 16 y r de 6 a 15; `--fijo` usa el juego fijo de 22 casos y con `--malla` 110; los casos sorteados traen además el flujo de `--flujo`, para las Variantes 3 y 4, y el presupuesto conjunto, para la 2) en `pruebas/casos_temporales/` y los prueba llamando a `run_all.py` con `--salida pruebas/resultados_temporales/`; imprime las tablas de comparación. Ambas carpetas se **vacían y reescriben** en cada corrida y están en `.gitignore`. `--solo-generar` no prueba. Semilla fija: mismos parámetros, mismos casos. Lo mismo está en el visor, en `/aleatorios` (modo «las dos partes»; allí también hay los modos «solo Parte 1» y «solo Parte 2», en memoria, hasta 5.000 casos por densidad en el voraz). Pruebas en `tests/test_generacion_casos.py`. |

## Resolver un caso con la DP de la Parte 1

Para correr todos los casos desde la terminal está `run_all.py` (arriba). Para resolver uno solo desde Python, en la raíz:

```
python3 -c "
import sys; sys.path.insert(0, 'src')
from aceleracion.base.lectura import leer_instancia
from aceleracion.base.resolver import resolver_caso
from aceleracion.base.traza import formatear_caso
print(formatear_caso(resolver_caso(leer_instancia('ruta/al/caso.json'))))   # solo .json
"
```

Imprime las etapas aceleradas, costo, ahorro, duración final, tiempo de la DP, la comprobación de la solución, el óptimo por fuerza bruta si n ≤ 12, las decisiones etapa por etapa y la tabla DP (solo si B ≤ 100). Si la instancia no cumple las restricciones lanza `ErrorDeEntrada` (resolver) o `ErrorDeLectura` (lector) con un mensaje claro. Guía de cada archivo: sección 2 del manual técnico (`docs/entregables/Manual técnico.docx`).

## Enfoques sobre el voraz (`src/auditoria/base/enfoques/`, se versiona)

| Comando | Ruta desde donde se ejecuta | Para qué sirve |
| --- | --- | --- |
| `python3 src/auditoria/base/enfoques/comparacion/experimento.py [--instancias N] [--semilla S]` | Raíz | Compara el voraz base con los enfoques de esenciales, parejas, rareza y todo junto contra el óptimo exacto por fuerza bruta (n ≤ 12): instancias aleatorias de tres densidades (por defecto 3000 cada una, semilla 2026), familia de cebos, la instancia más chica donde cada enfoque empeora, instancias grandes (n de 20 a 30, sin mínimo real), tiempos con n = r de 20 a 160 y la contribución de cada ingrediente. Tarda unos 20 s. Las pruebas de los enfoques están en `tests/test_enfoques.py` (las corre el `pytest` de arriba). |

| `python3 src/aceleracion/base/enfoques/dp_por_valor/experimento.py [--semilla S]` | Raíz | Compara la DP base (Θ(n·B)) con la DP por valor (Θ(n·D), D = Σ d_i) en familias de instancias con B grande y D chica, al revés y parecidas: tamaño de cada tabla, tiempo, si dan el mismo ahorro y cuál elige la selección automática; con B y D enormes ninguna cabe. Semilla por defecto 2026; tarda unos 5 s. Las pruebas están en `tests/test_enfoque_dp_por_valor.py`. |

| `python3 src/auditoria/variante1_ponderada/experimento_ponderada.py [--instancias N] [--semilla S] [--sin-tiempos]` | Raíz | Verificación experimental de la variante 1 (voraz ponderado): con las tres familias de densidad (rala, media, densa) genera N instancias por familia (1000 por defecto; n de 3 a 12, r de 3 a 14, costos de 1 a 20), compara el costo del voraz con el mínimo real por fuerza bruta y con H(d), e imprime una tabla (óptimo, razón media y máxima, instancias que superan H(d)) y los tiempos con n = r de 20 a 320 (mediana de 5 corridas; dependen de la máquina). Las tres familias comparten un solo generador con semilla fija: con la semilla 2026 da 735, 645 y 650 óptimos (2030 de 3000), peor razón 1,909 y 0 por encima de H(d). Termina con código 1 si alguna instancia supera la cota. Pruebas en `tests/test_experimento_ponderada.py`. |
| `python3 src/auditoria/base/enfoques/comparacion/ablacion.py [--instancias N] [--semilla S]` | Raíz | Imprime la tabla de las ocho combinaciones de ingredientes (voraz base, esenciales, rareza, parejas y sus combinaciones) sobre N instancias aleatorias por familia de densidad (ralo, medio, denso; n ≤ 12 para tener el mínimo real por fuerza bruta): cuántas veces no llega al mínimo, cuántas mejora, empata o empeora al voraz base, la razón máxima respecto del mínimo y cuántas veces se pasa de la cota H(d). Por defecto 3000 por familia y semilla 2026 (las 9000 instancias de las que salen las cifras del visor); tarda unos 7 s. Es la misma prueba de la sección 4 del visor del voraz. Con 300 por familia tarda menos de 1 s. |
| `python3 src/aceleracion/base/enfoques/dp_por_valor/pruebas_aleatorias.py [--instancias N] [--semilla S] [--n-min A --n-max B] [--costo-min A --costo-max B] [--ahorro-min A --ahorro-max B] [--presupuesto-pct P]` | Raíz | Pruebas aleatorias de la Parte 1 (las mismas de la sección 4 del visor): genera hasta 500 instancias con semilla fija y rangos a elección, corre las dos tablas de la DP (por presupuesto y por valor) y comprueba que dan el mismo ahorro (y, con n ≤ 12, que aciertan a la fuerza bruta). Agrupa los casos según B menor, igual o mayor que D = Σ d_i y muestra, por grupo, las celdas y el tiempo medio de cada tabla y en cuántos casos la de menos celdas fue también la más rápida. Una tabla de más de 1.500.000 celdas no se corre (se cuenta) y todo se corta a los 25 s. Por defecto 200 casos, n de 5 a 30, costos y ahorros de 1 a 30, B = 50 % del costo total (gana presupuesto); con `--costo-min 1000 --costo-max 9999 --ahorro-max 9` gana valor. Las pruebas están en `tests/test_pruebas_aleatorias.py`. |
| `python3 pruebas/casos_propios/pd/generar_casos.py [--salida CARPETA]` | Raíz | Genera los 44 casos propios de la Parte 1 (JSON con el formato del ejemplo de la profesora: bordes, la razón ahorro/costo que falla, empates, 16 casos donde gana la tabla por valor —costos grandes y ahorros chicos—, de ellos 8 donde la de presupuesto también cabe y puede correr (comparables), 6 donde gana la de presupuesto, un empate B = D, mezclas, n de 8 a 400 y un caso que debe dar error por memoria) y un `README.md` con la tabla de casos. Cada archivo trae su descripción y el resultado calculado con el código del proyecto. Semilla fija: reproduce los mismos archivos. Por defecto escribe en `pruebas/casos_propios/pd/`. Las pruebas están en `tests/test_casos_propios_pd.py`. |

| `python3 pruebas/casos_propios/voraz/convertir_a_json.py` | Raíz | **Ya sin entrada (2026-11-06):** convertía los `.txt` de `txt_originales/` a `.json`, pero esos `.txt` se borraron por decisión del grupo; quedan solo los 20 `.json` de `pruebas/casos_propios/voraz/`. El script se conserva por historia (pendiente decidir si se elimina). |

## Gráficas de la Parte 2

| Comando | Ruta desde donde se ejecuta | Para qué sirve |
| --- | --- | --- |
| `python3 src/auditoria/base/experimento_graficas.py [--instancias N] [--semilla S] [--salida CARPETA]` | Raíz | Genera las 9000 instancias de la Parte 2 (3 familias × 3000, semilla 2026), compara el voraz con el mínimo real y con H(d), mide el tiempo del voraz en seis tamaños (n = 20 a 320, mediana de 7 corridas) y escribe en `pruebas/resultados_propios/parte2_graficas/`: `datos_9000.csv`, `resumen.json`, `tiempos.csv`, `figura_razon.svg`, `figura_tiempo.svg` y `vista_previa.html`. Las cifras coinciden con la Tabla 3 del informe. |
| `soffice --headless --convert-to png --outdir pruebas/resultados_propios/parte2_graficas pruebas/resultados_propios/parte2_graficas/figura_tiempo.svg pruebas/resultados_propios/parte2_graficas/figura_razon.svg` | Raíz | Convierte las dos figuras SVG a PNG (1801 × 1121) para insertarlas en el informe. Requiere LibreOffice. |

## Gráficas de la Parte 1 y la Variante 2 (del integrante 1)

| Comando | Ruta desde donde se ejecuta | Para qué sirve |
| --- | --- | --- |
| `python3 src/aceleracion/base/experimento_graficas.py [--semilla S] [--salida CARPETA] [--mediciones CARPETA]` | Raíz | Mide la DP de la Parte 1 barriendo n y B (mediana de 7 corridas) y la pérdida de la Variante 2 al barrer el presupuesto conjunto (instancia sintética y caso de la profesora, solo completas y con parciales). Mide además el tiempo de la Variante 2 contra su T en tres barridos de cinco tamaños (`variante2_tiempo.csv` y `.json`). Sin opciones **sobrescribe** `pruebas/resultados_propios/parte1_v2_graficas/` y `resultados/mediciones/`. Los tiempos dependen de la máquina. |
| `python3 -m pytest tests/test_variante2.py tests/test_generador_dag.py` | Raíz, con el venv activo | Pruebas de la Variante 2 y del generador de DAG. |

## Gráficas de la Variante 3

| Comando | Ruta desde donde se ejecuta | Para qué sirve |
| --- | --- | --- |
| `python3 src/aceleracion/variante3_paralelo/experimento_graficas.py [--semilla S] [--salida CARPETA] [--mediciones CARPETA] [--rapido]` | Raíz | Mide el exacto (n de 8 a 18) y la heurística (n de 50 a 800) y compara los dos en 200 instancias por tamaño (n de 6 a 14). Escribe CSV, SVG y vista previa en `pruebas/resultados_propios/parte3_graficas/` y los JSON `v3_*.json` en `resultados/mediciones/`. `--rapido` usa tamaños menores, solo para probar. Tarda alrededor de un minuto. |
| `python3 -m pytest tests/test_experimento_graficas_v3.py` | Raíz, con el venv activo | Pruebas del experimento de la Variante 3. |
| `soffice --headless --convert-to png --outdir CARPETA CARPETA/figura.svg` | Raíz | Convierte una figura SVG a PNG para insertarla en el informe. Requiere LibreOffice. |

## Datos de la segunda entrega

| Comando | Ruta desde donde se ejecuta | Para qué sirve |
| --- | --- | --- |
| `python3 run_all.py --casos data/data-segunda-entrega/g3 --salida CARPETA` | Raíz | Corre todo sobre los datos del grupo 3 y escribe las evidencias en CARPETA: `variante_2` en la Variante 2, `variante_3` en la 3 y `variante_4` en la 4. |
| `python3 run_all.py --casos casos/ --salida resultados/ --mediciones` | Raíz | Además de las evidencias, vacía `resultados/mediciones/` y la regenera con los cinco experimentos (unos minutos). También reescribe las figuras de `pruebas/resultados_propios/`. |
| `python3 src/aceleracion/variante4_cruces/experimento_graficas.py [--semilla S] [--salida CARPETA] [--mediciones CARPETA] [--rapido]` | Raíz | Mide el exacto, la heurística y la mochila sobre una ruta en grafos con cruces (mediana de 7) y cuántas veces los métodos rápidos dan el óptimo. |
| `python3 src/auditoria/variante1_ponderada/experimento_ponderada.py [--mediciones CARPETA] [--salida CARPETA] [--solo-imprimir]` | Raíz | Ahora guarda además `variante1_tiempo.json`, `variante1_razon.json` y las figuras, con completas y parciales; `--solo-imprimir` no escribe archivos. |
| `python3 src/auditoria/base/experimento_graficas.py --mediciones CARPETA` | Raíz | Las gráficas de la Parte 2 también guardan `parte2_tiempo.json` y `parte2_razon.json`, que lee el visor. |
| `python3 run_all.py --casos pruebas/casos_propios/variante3 --salida CARPETA` | Raíz | Casos propios del paralelo sin cruce (aristas de la guía, B = 4): el simulado y el que reproduce las cifras de la guía. |
| `python3 run_all.py --casos pruebas/casos_propios/variante4 --salida CARPETA` | Raíz | Casos propios de la Variante 4 (ramas que se cruzan): el simulado y el que reproduce las cifras de la guía. |
| `python3 run_all.py --casos CASOS --salida CARPETA --partes variante4` | Raíz | Solo la Variante 4, sobre cualquier caso con `flujo` aunque no se declare `paralelo_con_cruces`. Opciones de `--partes`: `parte1 parte2 variante variante2 variante3 variante4`. |
| `python3 -m pytest tests/test_lectura_presupuesto_conjunto.py` | Raíz, con el venv activo | Pruebas de lectura de los casos que solo traen el presupuesto conjunto. |

## Codificación asistida con Command Code

| Comando | Ruta desde donde se ejecuta | Para qué sirve |
| --- | --- | --- |
| `cmd -p "INSTRUCCIONES" -m zai-org/glm-5.3 --effort low --trust --skip-onboarding` | Raíz | Pide cambios a Command Code sin interfaz. En este modo no puede editar archivos ni usar la consola: se le piden los cambios como texto y se aplican y prueban aparte. `cmd --list-models` lista los modelos. |

## Visor (`frontend/`, se versiona)

| Comando | Ruta desde donde se ejecuta | Para qué sirve |
| --- | --- | --- |
| `python3 frontend/servidor.py` | Raíz | Levanta el visor local en `http://127.0.0.1:8765`: **página de inicio** para elegir la Parte 1 (`/aceleracion`: tabla de la programación dinámica paso a paso, con caso por archivo `.json`, formulario o texto, y selector entre la tabla por presupuesto y la tabla por valor) o la Parte 2 (`/auditoria`, voraz): página para subir un caso (`.json` o `.txt`), crearlo en el formulario o pegarlo como texto y ver la decisión paso a paso con lenguaje no técnico. Incluye un botón de voraz normal y tres botones de ingredientes combinables (esenciales / rareza / parejas) que cambian todo el paso a paso, la comparación entre las ocho combinaciones, el porqué de cada elección y el cuadro de costo total. Opciones: `--puerto N`, `--no-abrir`. Detener con Ctrl+C. Solo librería estándar y un navegador. Herramienta de demostración: no es un entregable (ver `frontend/README.md`). |
| `python3 frontend/fuerza_bruta_demo.py CASO [CASO ...]` | Raíz | Demostración de la fuerza bruta sobre uno o varios casos (`.json` o `.txt`): prueba las combinaciones por tamaño, muestra cuántas revisó de 2^n, el mínimo real, el tiempo y lo compara con el voraz. Solo con n ≤ 12; con más interacciones o si el caso no es factible avisa y no ejecuta. |

El visor incluye además las páginas `/conjunto` (Variante 2) y `/graficas` (mediciones ya guardadas). Pruebas: `python3 -m pytest tests/test_visor_conjunto.py tests/test_visor_tipo_caso.py tests/test_visor_graficas.py` desde la raíz (la detección del tipo de caso usa `node` si está instalado).

## Sustentación individual (presupuesto conjunto)

| Comando | Ruta desde donde se ejecuta | Para qué sirve |
| --- | --- | --- |
| `python3 run_all.py --casos datos_entrega/data-segunda-entrega/g3/ --lista sustentacion_individual/lista.txt --partes variante2 --salida sustentacion_individual/` | Raíz | Corre la Variante 2 con el dato de la sustentación y deja el resultado, el log y la traza de las tres reglas. |
| `.venv/bin/python -m pytest tests/test_reglas_variante2.py` | Raíz | Prueba las tres reglas: cobertura, presupuesto y que ninguna supere al exacto. |

Para que la variante devuelva el plan de una regla, se cambia `REGLA = None` por 1, 2 o 3 en `src/aceleracion/variante2_presupuesto/variante2.py` (rama local `sustentación-_variante_2_Mateo`) y se corre el primer comando con `--salida sustentacion_individual/regla<N>/`. Con `None` devuelve la solución exacta y pasan todas las pruebas; con una regla fallan las pruebas que esperan la salida exacta.

## Validación de documentos

| Comando | Ruta desde donde se ejecuta | Para qué sirve |
| --- | --- | --- |
| `soffice --headless --convert-to pdf --outdir /tmp/opencode "docs/entregables/Entregable 2.5v.docx"` | Raíz | Convierte el informe a PDF para comprobar que el `.docx` abre y revisar la paginación y las tablas. Requiere LibreOffice. No forma parte de la entrega. |
| `pdftotext -layout /tmp/opencode/informe.pdf -` | Cualquiera | Extrae el texto del PDF conservando el diseño para verificar títulos, numeración de tablas y referencias. Requiere `poppler-utils`. No forma parte de la entrega. |

## Pendiente

| Comando | Quién | Estado |
| --- | --- | --- |
| Correr todos los casos de `casos/` y generar las evidencias (resultado, tiempo y traza por caso) | Integrante 3 | Hecho con el caso `entrada_G3_mochila_20_nodos` (`python3 run_all.py --casos casos/ --salida resultados/`). Si llegan más casos, se copian en `casos/` y se corre de nuevo el mismo comando. |
| `pip install -r requirements.txt` | Integrante 3 | Hecho: `requirements.txt` existe (solo `pytest`). |
