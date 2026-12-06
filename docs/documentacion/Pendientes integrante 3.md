# Pendientes del integrante 3 para la entrega final

> Preparado por el integrante 2 el 2026-12-05, tras incorporar la entrega del integrante 1 (commit `f5456aa`).
> **Cambio en el reparto (2026-12-05):** la integrante 1 sigue en el grupo, pero no puede seguir trabajando en este proyecto porque se encargará de unos talleres del grupo. El integrante 2 asume lo que faltaba de su parte (Variante 2, gráficas de la Parte 1 y la Variante 2, y su texto del informe y del manual). El integrante 3 mantiene sus tareas.
> Entrega: 9 de diciembre de 2026. Fuente del reparto: «Proyecto ADA Grupo 3 — Tareas por integrante (entrega final, v2)».
> El estado descrito corresponde a lo que hay en el repositorio; la rama `origin/Integrante-3` tiene su último commit el 2026-11-06. Si hay trabajo sin publicar, conviene subirlo cuanto antes.

## 1. Necesario antes de congelar la versión

El trabajo descrito aquí parte de la rama `integrante2-entrega-final`: conviene actualizar la rama propia desde ella antes de empezar.

| # | Pendiente | Estado en el repositorio | Quién depende |
| --- | --- | --- | --- |
| 1 | **Mediciones:** que `run_all.py` invoque los experimentos y guarde sus JSON en `resultados/mediciones/`. | Ya existe `src/registro_mediciones.py` (`guardar(carpeta, archivo, contenido)`: añade la versión e integra `indice.json`); lo usan los experimentos de la Parte 1, la V2 y la V3. | Todos |
| 2 | **`run_all.py` con la Variante 2 y la Variante 3:** resultado, tiempo y traza por caso. | Solo corre Parte 1, Parte 2 y Variante 1. | Todos |
| 3 | **`run_all.py` genera los JSON de las gráficas** y vacía y reescribe completa `resultados/mediciones/`. | No genera mediciones. La limpieza actual solo borra archivos de la raíz de la salida, no esa subcarpeta. | Todos |
| 4 | **Página de gráficas en el visor:** leer los JSON, dibujar tiempo contra tamaño, curva teórica y cociente, y exportar la imagen. | No está. | Todos |
| 5 | **Gráficas de la Variante 1:** voraz ponderado contra n·r·min(n, r) y razón contra H(d), con parciales y completas. | `experimento_ponderada.py` imprime tablas, sin figuras ni JSON. | — |

### Datos de la segunda entrega (`data/data-segunda-entrega/g3/`)

- `run_all.py` los lee para la Parte 1, la Parte 2 y la Variante 1; falta que ejecute las Variantes 2 y 3 sobre ellos.
- En `variante_3.json` y `variante_4.json` (DAG que no son cadena) la Parte 1 trata las etapas como una cadena (por ejemplo, 127 → 99, cuando la ruta más larga sin acelerar es 69 y 75). Esa fila no describe el flujo: `run_all.py` debe marcarla o presentar la Variante 3.

### Visor

- El integrante 2 asume la página de gráficas (pendiente 4 de la tabla), acordado el 2026-12-05: no duplicarla.

## 2. Funciones que ya existen para conectar

| Parte | Lectura | Resolución | Traza |
| --- | --- | --- | --- |
| Variante 2 (`src/aceleracion/`) | `lectura_variante2.trae_datos`, `lectura_variante2.leer_instancia_variante2` | `variante2.resolver_variante2(inst_p1, opciones, B_conjunto)`; para «solo completas», `opciones.solo_completas()` | `traza_variante2.formatear_variante2` |
| Variante 3 (`src/cadena_paralela/`) | `lectura.trae_datos`, `lectura.leer_instancia` | `resolver.resolver_caso` | `traza.formatear_resultado` |
| Generador de DAG | — | `generador_dag.generar_dag(n, densidad, semilla)`, `generar_dag_con_m(n, m, semilla)` | `a_flujo` / `desde_flujo` |

El exacto de la Variante 3 tiene tope n = 20 y es lento (≈ 3 s en el caso de la profesora en el equipo del integrante 2).

## 3. Formato de las mediciones

Ya unificado: los JSON de la Parte 1, la V2 y la V3 llevan la versión del código, `indice.json` se arma desde un único módulo y todas las figuras usan la mediana. Falta exportar la Parte 2 a `resultados/mediciones/` (hoy escribe en `pruebas/resultados_propios/parte2_graficas/`). El JSON de la V2 usa filas completas, distinto de los puntos de tiempo: tenerlo en cuenta en el visor.

## 4. Repositorio, evidencias y documentos

- README: agregar la Variante 2 y la Variante 3 (qué está implementado y cómo se ejecuta).
- `COMANDOS.md` y `requirements.txt`: revisar que reflejen la versión final.
- Carpetas de casos para la Variante 2 y la Variante 3.
- Evidencias: resultado, tiempo y traza por caso de todo, generadas desde la misma versión del código.
- Informe y manual: el integrante 2 ya unió la V2, la V3 y la validación experimental. Falta agregar las gráficas de la V1 y, cuando `run_all.py` ejecute la V2 y la V3, actualizar la sección 8 del informe y las secciones 2, 5, 6 y 7 del manual.
- Prueba cruzada: correr el código de otro integrante siguiendo solo el README.
- Revisión cruzada: el integrante 3 lee la teoría de la Variante 2 y la de la Variante 3.

## 5. Observaciones sobre el documento del integrante 1, a resolver antes de unirlo

Documento revisado: `Integrante1_Informe_y_Manual_EntregaFinal_v5.docx`. Se comparó con el código del commit `f5456aa`, antes de las correcciones de la sección 6.

| # | El documento dice | El código publicado hace |
| --- | --- | --- |
| 1 | 16 pruebas; 5 en `tests/test_variante2.py`, incluida `test_auditoria_costo_cero_respeta_exclusividad`. | 15 pruebas; 4 en ese archivo, sin la de exclusividad. |
| 2 | El generador de DAG ordena las aristas: O(n² + m log m). | No ordena: O(n²). |
| 3 | Tiempos de 2,72 a 114,13 ms (barrido en n), 2,63 a 97,96 ms (barrido en B) y 294,3 ns por celda. | Los CSV publicados dan 2,73 a 127,26 ms, 3,27 a 98,51 ms y ≈ 307 ns por celda. |
| 4 | La depuración elimina toda opción cuya cobertura ya cubra el resto de la solución. | `depurar` solo quita una parcial cuando también está elegida la completa de la misma interacción. |
| 5 | El cociente T/(n·B) «se mantiene» alrededor de la media. | En el barrido en n sube de ≈ 273 a ≈ 398 ns por celda; conviene explicar la subida. |

Las diferencias 1 a 3 indican que el documento sale de una versión distinta de la publicada. Como la integrante 1 está ahora a cargo de los talleres del grupo, el integrante 2 asume su parte: manda el código del repositorio, el documento se ajusta a él y las figuras y cifras se regeneran desde la versión congelada.

## 6. Correcciones aplicadas por el integrante 2 a la Variante 2 (2026-12-05, en la rama `integrante2-entrega-final`)

Ya reflejadas en el informe y el manual:

- Traza: la línea de la cota ahora dice «costo máximo garantizado del voraz: H(d) * a*» (antes imprimía a* en lugar de H(d)).
- `resolver_variante2` admite mezclar costos 0 y positivos: las opciones gratis se toman, y a* y el voraz se calculan sobre las categorías pendientes. La complejidad suma O(q·r) por esa reducción y T_a* se evalúa sobre la instancia residual (ver el bloque de costo de `variante2.py`). Sin costos 0, el resultado no cambia.
- `tests/test_variante2.py` tiene 7 pruebas (18 con las del generador): se agregaron la de la traza, la fuerza bruta conjunta y la de exclusividad con costo 0.
- Gráfica nueva `pruebas/resultados_propios/parte1_v2_graficas/figura_v2_perdida_profesora.svg`: pérdida real y cota en el caso de la profesora, solo completas y con parciales. El CSV, la vista previa y el JSON de la Variante 2 incluyen ambas versiones.
- `resolver_variante2` ejecuta la DP una sola vez y lee de su última fila los ahorros del voraz y de la cota.
- La Variante 2 usa `optimo_de_referencia` como paso exacto para a*; se aclaró en `verificacion_exacta.py` y en `CLAUDE.md`.
