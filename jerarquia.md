# Jerarquía de documentación del proyecto — COVID-19 México (2020–2026)

> Este archivo lleva el registro, **carpeta por carpeta y en orden de avance**,
> del proceso de documentación final del proyecto: análisis de scripts y
> reportes existentes, generación de gráficas faltantes y creación de un
> `final.md` por carpeta que unifica toda su información (insumo único para
> el reporte completo generado por IA).
>
> No sustituye a `secuencia_pipeline.md` (que documenta el **pipeline de
> datos** en sí — entradas, salidas y transformaciones entre carpetas). Este
> archivo documenta el **avance del proceso de documentación** sobre ese
> pipeline, en el mismo orden en que ocurre el flujo de datos, para poder
> detectar a tiempo huecos, redundancias o incoherencias de secuencia.

---

## Orden de avance

| # | Carpeta | Estado | `final.md` | Gráficas generadas |
|:-:|---------|:------:|:----------:|--------------------|
| 1 | `general` | ✅ Completado (2026-06-06) | `general/final.md` | 3 — ver abajo |
| 2 | `nac_res_22` | ✅ Completado (2026-06-06) | `nac_res_22/final.md` | 3 — ver abajo |
| 3 | `um_22` | ✅ Completado (2026-06-06) | `um_22/final.md` | 3 — ver abajo |
| 4 | `nac_res_um_suma` | ✅ Completado (2026-06-06) | `nac_res_um_suma/final.md` | 3 — ver abajo |
| 5 | `FINAL_CSV` | ✅ Completado (2026-06-06) | `FINAL_CSV/final.md` | 2 — ver abajo |
| 6 | `sequence` | ✅ Completado (2026-06-06) | `sequence/final.md` | 3 — ver abajo |
| 7 | `producto1` | ✅ Completado (2026-06-06) | `producto1/final.md` | 3 — ver abajo |

Este orden replica exactamente el del pipeline de datos descrito en
`secuencia_pipeline.md` (`general` → `nac_res_22` + `um_22` → `nac_res_um_suma`
→ `FINAL_CSV` → `sequence` → `producto1`), de modo que documentar "en orden de
avance" sea equivalente a documentar "en orden de flujo de datos". Si en algún
punto el orden de trabajo real se desvía de esta secuencia, quedará señalado aquí.

> ⚠️ **Incoherencia de secuencia detectada y corregida (2026-06-06):** al
> cerrar la documentación de `sequence`, esta tabla y la sección de cierre
> declararon —de forma **prematura**— que el pipeline terminaba ahí (6
> carpetas). Al recibir la instrucción de documentar `producto1`, se descubrió
> que esa carpeta **no aparecía en `secuencia_pipeline.md`** pese a tomar como
> entrada explícita el producto de `sequence`
> (`reporte.md`: *"Ruta original: `sequence/14_MUNICIPIO_RES_COMPLETO.csv`"*).
> Se reportó el hallazgo al usuario, quien confirmó que `producto1` es la
> **séptima y verdadera última etapa**. En consecuencia: (1) se añadió la
> sección "## Carpeta `producto1`" a `secuencia_pipeline.md`; (2) se agregó la
> fila 7 a esta tabla; y (3) se **reescribió por completo** la sección de
> cierre "Revisión final de extremo a extremo" (ver más abajo) para cubrir las
> 7 entradas — la versión anterior, que declaraba el cierre en `sequence`,
> queda sustituida en su totalidad.

---

## 1. Carpeta `general` — ✅ Completado (2026-06-06)

**Posición en el pipeline:** primer eslabón. Recibe `CSV_ORIGINALES/` (7
archivos, 20,924,988 registros) y produce `CSV_DEDUPLICADOS/` (7 archivos,
43 columnas, esquema canónico, 20,924,988 registros — 0 eliminados).

### Trabajo realizado en este avance
1. **Análisis de contenido:** se revisaron los 5 scripts (`paso1_analisis_encabezados.py`
   … `paso5_auditoria_catalogos.py`) y sus 5 reportes (`reporte_*.md`) ya
   existentes en `general/`.
2. **Gráficas generadas (faltaban):** se creó `general/paso6_graficas.py`,
   que produce 3 imágenes PNG guardadas en la propia carpeta:
   - `grafica_paso1_encabezados.png` — registros y columnas por año (quiebre de esquema 40→42 cols en 2024)
   - `grafica_paso3_limpieza_fecha_def.png` — % de `FECHA_DEF` sustituido por `"NA"` por año
   - `grafica_paso4_deduplicacion.png` — filas procesadas vs. duplicados eliminados por año (0 duplicados)

   Los pasos 2 (normalización) y 5 (auditoría de catálogos) **no** recibieron
   gráfica propia: su contenido es estructural/cualitativo (mapeo de esquema
   y verificación ✅/❌ contra catálogo), sin series numéricas año-a-año aptas
   para graficar. Esta decisión y su justificación quedan documentadas en
   `general/final.md` §3 y §6.
3. **Verificación de coherencia numérica:** cada cifra usada en las 3 gráficas
   se contrastó contra su tabla fuente en el `reporte_*.md` correspondiente
   (incluyendo aserciones `assert` en el propio script que verifican que las
   sumas coinciden con los totales documentados). **Resultado: sin conflictos**
   — las gráficas son una representación visual exacta de resultados ya
   publicados y verificados; no se recalculó nada sobre los ~21 millones de
   filas de origen.
4. **`general/final.md` creado:** unifica los 5 scripts, 5 reportes y 3
   gráficas en un solo documento de síntesis, con un resumen ejecutivo final
   (§8) listo para enviarse a la IA generadora del reporte completo.

### Revisión de coherencia de esta entrada contra `general/final.md`
- ✅ El número de registros de entrada/salida (20,924,988) coincide entre
  `final.md` §1/§8 y los reportes `reporte_analisis_encabezados.md` y
  `reporte_deduplicacion.md`.
- ✅ El esquema canónico de salida (43 columnas) coincide en `final.md` §1, §3
  y §8 con `reporte_normalizar_archivos.md` y `reporte_auditoria_catalogos.md`.
- ✅ Las 3 gráficas listadas en `final.md` §7 corresponden 1:1 con los archivos
  PNG generados y con los pasos 1, 3 y 4 (no hay gráficas huérfanas ni pasos
  sin mención).
- ✅ Sin información redundante o contradictoria detectada entre `final.md` y
  los reportes originales de la carpeta.

### Incoherencias de secuencia detectadas
Ninguna. `general` es, en efecto, el primer eslabón del pipeline según
`secuencia_pipeline.md`, y coincide con ser la primera carpeta documentada en
este archivo. El nuevo script `paso6_graficas.py` extiende la numeración local
de la carpeta de 5 a 6 pasos — es puramente aditivo (visualización sobre
resultados ya existentes) y no modifica ni reordena los pasos 1-5 ya
documentados en `secuencia_pipeline.md`.

---

## 2. Carpeta `nac_res_22` — ✅ Completado (2026-06-06)

**Posición en el pipeline:** segundo eslabón. Recibe `CSV_DEDUPLICADOS/`
(salida del paso4 de `general/`; 7 archivos, 20,924,988 registros, esquema
canónico de 43 columnas) y produce
`CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_dedup.csv` (**438,357**
registros únicos vinculados a la entidad 22 — Querétaro).

### Trabajo realizado en este avance
1. **Análisis de contenido:** se revisaron los 3 scripts (`paso1_filtrado.py`,
   `paso2_concatenacion.py`, `paso3_deduplicacion.py`) y sus 3 reportes
   (`reporte_filtrado.md`, `reporte_concatenacion.md`, `reporte_deduplicacion.md`).
2. **Gráficas generadas (faltaban):** se creó `nac_res_22/paso4_graficas.py`,
   que produce 3 imágenes PNG guardadas en la propia carpeta:
   - `grafica_paso1_filtrado_por_anio.png` — registros filtrados por año + % del total nacional anual (evidencia que el pico de 5.57% en 2024 es un artefacto del cambio de denominador nacional, no un aumento real de casos)
   - `grafica_paso1_composicion_vinculo.png` — composición del vínculo con la entidad 22 (61.63% ambas / 33.58% solo residencia / 4.79% solo nacimiento)
   - `grafica_paso3_deduplicacion_global.png` — comparación concatenado (444,278) → final deduplicado (438,357), resaltando los 5,921 duplicados cross-año (−1.333%) eliminados

   El **paso2 (concatenación) no recibió gráfica propia**: su distribución de
   filas por año es numéricamente idéntica a la de "registros filtrados" del
   paso1 (la concatenación no agrega ni elimina registros), por lo que una
   segunda gráfica de barras habría duplicado `grafica_paso1_filtrado_por_anio.png`
   sin aportar información nueva — y el propio `reporte_concatenacion.md` ya
   incluye un gráfico de barras en ASCII con esa misma distribución. Esta
   decisión y su justificación quedan documentadas en `nac_res_22/final.md` §3 y §5.
3. **Verificación de coherencia numérica:** cada cifra usada en las 3 gráficas
   se contrastó contra su tabla fuente (`reporte_filtrado.md` tablas
   "Resultado por archivo" e "Interpretación de los contadores";
   `reporte_deduplicacion.md` tabla "Resultado"), con `assert` en el script
   que verifican que las sumas cuadran (444,278 filtrados = suma de los 7 años
   = suma de los 3 tipos de vínculo; 444,278 − 5,921 = 438,357). **Resultado:
   sin conflictos.**
4. **`nac_res_22/final.md` creado:** unifica los 3 scripts, 3 reportes y 3
   gráficas en un documento de síntesis con resumen ejecutivo (§6).

### Revisión de coherencia de esta entrada contra `nac_res_22/final.md`
- ✅ El número de registros de entrada (20,924,988, desde `CSV_DEDUPLICADOS/`)
  coincide exactamente con el de **salida** documentado en la entrada §1 de
  `general` — confirma el empalme correcto entre ambas carpetas, sin huecos
  ni reprocesos.
- ✅ Los totales encadenados cuadran en cascada: 20,924,988 → 444,278 (filtrado,
  2.12%) → 444,278 (concatenado, sin cambio) → 438,357 (deduplicado global,
  −1.333%). Las cuatro cifras aparecen consistentes entre `final.md` §1, §2,
  §3, §4 y §6, y coinciden con los tres `reporte_*.md` originales.
- ✅ Las 3 gráficas listadas en `final.md` §5 corresponden 1:1 con los PNG
  generados; la ausencia deliberada de gráfica para el paso2 está explicada
  y no deja vacíos sin justificar.
- ✅ Sin información redundante o contradictoria entre `final.md` y los
  reportes originales de la carpeta.

### Incoherencias de secuencia detectadas
Ninguna. `nac_res_22` es, en efecto, el segundo eslabón documentado en
`secuencia_pipeline.md`, y su entrada (`CSV_DEDUPLICADOS/`, 20,924,988
registros) **empalma exactamente** con la salida registrada en la entrada de
`general` — primer indicio fuerte de que la secuencia documental sigue el
orden real del flujo de datos sin saltos. El nuevo script `paso4_graficas.py`
extiende la numeración local de la carpeta de 3 a 6 — mismo patrón aditivo que
`general/paso6_graficas.py`: visualización sobre resultados ya existentes, sin
alterar los pasos 1-3 ya documentados.

> **Nota de consistencia de numeración:** tanto en `general` como en
> `nac_res_22` el script de gráficas se numeró como "el siguiente paso libre"
> de la carpeta (`paso6` y `paso4` respectivamente). Es un patrón coherente
> y reproducible — si se continúa así en las carpetas restantes, cada una
> tendrá su propio script de gráficas numerado al final de su secuencia local,
> sin que esto deba confundirse con un paso de transformación de datos.

---

## 3. Carpeta `um_22` — ✅ Completado (2026-06-06)

**Posición en el pipeline:** rama paralela a `nac_res_22` (mismo nivel, no
secuencial respecto a ella). Parte del **mismo punto de entrada**
(`CSV_DEDUPLICADOS/`, salida del paso4 de `general/`; 7 archivos, 20,924,988
registros) y produce `CSVs_FINAL_um_22/COVID19MEXICO_um22_dedup.csv`
(**5,480** registros — pacientes foráneos atendidos en unidades médicas de
Querétaro).

> ✅ **Verificación anticipada en la entrada anterior — confirmada.** La nota
> dejada en el "Próximo avance" de la entrada de `nac_res_22` (verificar que
> `um_22` parte de `CSV_DEDUPLICADOS/`, no de la salida de `nac_res_22`) se
> comprobó como **correcta**: `filtrar_um22.py` lee de `CSV_DEDUPLICADOS/`
> (línea 5 del script) y `reporte_um22.md` lo confirma explícitamente. Ambas
> ramas son paralelas e independientes, tal como describe `secuencia_pipeline.md`.

### Trabajo realizado en este avance
1. **Análisis de contenido:** se revisaron los 2 scripts (`filtrar_um22.py`,
   `dedup_global_um22.py`) y el reporte `reporte_um22.md` — el más extenso del
   proyecto hasta ahora, ya que funciona como un **reporte de auditoría
   transversal**: además de documentar el filtro UM==22 propio de esta
   carpeta, re-examina y valida los resultados de `nac_res_22` contra cifras
   de referencia de un "maestro" (fuente de verificación independiente).
2. **Gráficas generadas (faltaban):** se creó `um_22/paso3_graficas.py` —
   primer script de la carpeta numerado como "paso" (antes solo existían
   `filtrar_um22.py` / `dedup_global_um22.py` con nombres descriptivos; se
   adoptó la convención de `general` y `nac_res_22` para el script nuevo,
   sin renombrar los scripts originales). Produce 3 PNG:
   - `grafica_filtro_um22_por_anio.png` — registros foráneos filtrados por año (5,710 pre-dedup)
   - `grafica_convergencia_um22_maestro.png` — barras agrupadas pre-dedup / post-dedup / maestro, visualizando cómo 2026 colapsa de 243 a 13 (maestro: 12) tras eliminar 230 duplicados cross-año
   - `grafica_validacion_nac_res_vs_maestro.png` — diferencia anual del pipeline `nac_res_22` frente al maestro, mostrando que Σ diferencias (5,921) = duplicados cross-año eliminados en `nac_res_22` (5,921)
3. **Verificación de coherencia numérica:** además de contrastar cifras contra
   `reporte_um22.md`, se cruzó la cifra de "5,921 duplicados cross-año" citada
   en la validación NAC/RES de este reporte contra la ya documentada en
   `nac_res_22/reporte_deduplicacion.md` (también 5,921) — **coinciden
   exactamente**, lo que refuerza la consistencia entre ambas carpetas. Los
   `assert` del script verifican además que pre-dedup − post-dedup = 230 y
   que post-dedup = maestro = 5,480. **Resultado: sin conflictos.**
4. **`um_22/final.md` creado:** unifica los 2 scripts, el reporte (incluida su
   sección de validación cruzada de `nac_res_22`) y las 3 gráficas, con
   resumen ejecutivo (§6).

### Decisión de documentación importante: la validación cruzada de `nac_res_22` se documentó AQUÍ, no allá
`reporte_um22.md` §3 compara los resultados de `nac_res_22` contra el
"maestro" — información que **temáticamente** pertenece a `nac_res_22`, pero
que **físicamente** se generó y vive en el reporte de `um_22`. Se decidió
documentarla (y graficarla) en `um_22/final.md` §4, **sin** retroceder a
modificar `nac_res_22/final.md` (que ya estaba completo y no mencionaba esta
validación porque no existía en sus reportes en ese momento). Retroceder a
añadirla allí habría creado **dos copias de la misma información** en
carpetas distintas — exactamente el tipo de redundancia que este archivo
`jerarquia.md` debe detectar y evitar. La referencia cruzada queda señalada
explícitamente en ambos sentidos: `um_22/final.md` §4 indica que los datos
"no son nuevos" y de dónde provienen conceptualmente.

### Revisión de coherencia de esta entrada contra `um_22/final.md`
- ✅ El universo de entrada (`CSV_DEDUPLICADOS/`, 20,924,988 registros) es
  idéntico al de `nac_res_22` — confirma que ambas ramas parten del mismo
  punto, sin solapamiento ni doble procesamiento del pipeline `general`.
- ✅ La cifra de 5,921 duplicados cross-año aparece en `um_22/final.md` §4 y
  en `nac_res_22/final.md` §4 con el **mismo valor** y la **misma
  explicación causal** (re-publicaciones concentradas en el archivo 2026) —
  validado como consistente, no contradictorio.
- ✅ Las 3 gráficas listadas en `final.md` §5 corresponden 1:1 con los PNG
  generados y con las secciones §2, §3 y §4 del reporte.
- ✅ Sin información redundante real entre `um_22/final.md` y
  `nac_res_22/final.md`: aunque ambos mencionan la cifra de 5,921 duplicados,
  lo hacen desde ángulos distintos y complementarios (uno la reporta como
  resultado de su propia deduplicación; el otro la usa como evidencia de
  validación externa) — es referencia cruzada, no duplicación de contenido.

### Incoherencias de secuencia detectadas
Ninguna en el flujo de datos. Sí se identificó (y resolvió mediante una
decisión documentada explícitamente, ver arriba) un **riesgo de redundancia
documental**: la información de validación cruzada de `nac_res_22` podía
terminar duplicada en dos `final.md`. Se optó por mantenerla en una sola
ubicación (`um_22/final.md`, donde se originó) con referencia cruzada en
ambos sentidos — siguiendo exactamente el mandato de este archivo de
"revisar que no haya información redundante, repetida, etc."

---

## 4. Carpeta `nac_res_um_suma` — ✅ Completado (2026-06-06)

**Posición en el pipeline:** cuarto eslabón — **punto de convergencia** de
las dos ramas paralelas (`nac_res_22` y `um_22`). No produce un CSV nuevo:
suma los dos productos finales (438,357 + 5,480 = **443,837** registros
únicos vinculados a la entidad 22 — Querétaro) y valida el total combinado
contra el "maestro" (referencia externa).

> ✅ **Predicción de la entrada anterior — confirmada con exactitud.** El
> "Próximo avance" dejado en la entrada de `um_22` anticipaba que
> `438,357 + 5,480 = 443,837`. El reporte de esta carpeta confirma esa cifra
> exacta **y además** revela que coincide perfectamente con el maestro
> (diferencia = 0) — un dato adicional no anticipado, pero plenamente
> coherente con el resto del proyecto.

### Trabajo realizado en este avance
1. **Análisis de contenido:** se revisó el script `suma_por_anio.py` y su
   reporte `reporte_suma.md` (el único par script/reporte de la carpeta).
   Se verificó la consistencia interna de los tres diccionarios de referencia
   embebidos en el script (`TEACHER_NAC_RES`, `TEACHER_UM`, `TEACHER_SUMA`:
   `TEACHER_NAC_RES[año] + TEACHER_UM[año] == TEACHER_SUMA[año]` para los 7
   años) y se confirmó que `TEACHER_UM` es **idéntico** al diccionario
   `TEACHER` ya usado en `um_22/dedup_global_um22.py` — ambos scripts citan la
   misma referencia externa, sin discrepancias.
2. **Gráficas generadas (faltaban — la carpeta no tenía ninguna):** se creó
   `nac_res_um_suma/paso2_graficas.py` (la carpeta solo tenía `suma_por_anio.py`,
   considerado implícitamente "paso 1"; el script de gráficas extiende la
   numeración local a 2 pasos — mismo patrón aditivo que las carpetas previas).
   Produce 3 PNG:
   - `grafica_convergencia_total_maestro.png` — tres barras: pre-dedup (449,988) → post-dedup (443,837) → maestro (443,837), resaltando la coincidencia EXACTA tras eliminar 6,151 duplicados cross-año combinados
   - `grafica_comparacion_anual_maestro.png` — panel doble: comparación anual "mi suma" vs. "maestro" + diferencia anual, evidenciando que 2026 concentra casi toda la discrepancia (+6,185)
   - `grafica_desglose_duplicados_cross_anio.png` — desglose de los 6,151 duplicados cross-año combinados: 5,921 (NAC/RES) + 230 (UM==22)
3. **Verificación de coherencia numérica:** se contrastaron todas las cifras
   contra `reporte_suma.md` §4-§6, con `assert` que comprueban: suma pre-dedup
   = 449,988; suma post-dedup = maestro = 443,837 (diferencia 0); las 7
   diferencias anuales son exactamente
   `[+2,832, −1,588, −826, −349, −24, −79, +6,185]` y suman +6,151; y que
   `5,921 + 230 = 6,151` coincide con esa diferencia total. **Resultado: sin
   conflictos** — todas las sumas y desgloses cuadran exactamente.
4. **`nac_res_um_suma/final.md` creado:** unifica el script, el reporte y las
   3 gráficas en un documento de síntesis con resumen ejecutivo (§6), e
   incluye una nota explícita aclarando por qué la "diferencia total" (+6,151,
   suma algebraica de las 7 diferencias anuales) y el "exceso aislado de 2026"
   (+6,185) son cifras distintas pero mutuamente consistentes (las
   diferencias negativas de otros años compensan parte del exceso de 2026).

### Revisión de coherencia de esta entrada contra `nac_res_um_suma/final.md`
- ✅ Las entradas (`CSVs_FINAL_nac_res_22/…_dedup.csv` con 438,357 filas y
  `CSVs_FINAL_um_22/…_dedup.csv` con 5,480 filas) **empalman exactamente**
  con las salidas finales documentadas en las entradas §2 y §3 de este mismo
  archivo — confirma que esta carpeta retoma sin huecos ni reprocesos los
  productos de ambas ramas paralelas.
- ✅ La cifra de "5,921 duplicados cross-año en NAC/RES" y "230 en UM==22"
  citadas en `final.md` §4 coinciden exactamente con las ya documentadas en
  `nac_res_22/final.md` §4 y `um_22/final.md` §3 respectivamente — referencia
  cruzada consistente, no recalculada ni contradicha.
- ✅ El total combinado (443,837) y su coincidencia exacta con el maestro
  (diferencia = 0) son consistentes en `final.md` §1, §3 y §6, y con la
  predicción dejada en el "Próximo avance" de la entrada de `um_22`.
- ✅ Las 3 gráficas listadas en `final.md` §5 corresponden 1:1 con los PNG
  generados.
- ✅ Sin información redundante: aunque `final.md` reutiliza las cifras de
  duplicados cross-año (5,921 y 230) ya documentadas en `nac_res_22` y
  `um_22`, lo hace explícitamente como **insumo para explicar la diferencia
  de la suma** (un ángulo nuevo: "por qué el total pre-dedup no coincide con
  el maestro"), no como una repetición de su análisis original — la misma
  lógica de referencia cruzada, sin duplicación, que ya se aplicó entre
  `nac_res_22` y `um_22`.

### Incoherencias de secuencia detectadas
Ninguna. `nac_res_um_suma` ocupa, en efecto, el cuarto lugar en
`secuencia_pipeline.md` (punto de convergencia tras las dos ramas paralelas),
y sus entradas empalman exactamente con las salidas de `nac_res_22` y
`um_22` documentadas en las entradas §2 y §3. La verificación lógica de que
ambos criterios de filtrado son mutuamente excluyentes (señalada como
pendiente de confirmar en el "Próximo avance" anterior) quedó **confirmada
doblemente**: por diseño (criterios `NAC/RES==22` vs. `UM==22 AND NAC!=22 AND
RES!=22` son disjuntos por construcción) y empíricamente (el total post-dedup
converge exacto con el maestro, sin necesidad de deduplicar entre ambos
conjuntos).

---

## 5. Carpeta `FINAL_CSV` — ✅ Completado (2026-06-06)

**Posición en el pipeline:** quinto eslabón — produce el **archivo final
consolidado y definitivo del proyecto**. Recibe los dos productos finales de
las ramas paralelas (`CSVs_FINAL_nac_res_22/…_dedup.csv`, 438,357 filas, y
`CSVs_FINAL_um_22/…_dedup.csv`, 5,480 filas) y los concatena en
`COVID19MEXICO_entidad22_final.csv` (**443,837** filas · 43 columnas),
verificando además que la unión no contiene duplicados.

> ✅ **Empalme con la entrada anterior — confirmado.** El universo de entrada
> de `FINAL_CSV` (438,357 + 5,480 = 443,837) es exactamente el mismo que la
> "suma post-dedup" ya validada contra el maestro en la entrada de
> `nac_res_um_suma` — sin huecos, reprocesos ni cifras nuevas que reconciliar.

### Trabajo realizado en este avance
1. **Análisis de contenido:** se revisaron los 2 scripts
   (`paso1_concatenacion.py`, `paso2_analisis_duplicados.py`) y el reporte
   `reporte_concatenacion_final.md`.
2. **Gráficas generadas (faltaban — la carpeta no tenía ninguna):** se creó
   `FINAL_CSV/paso3_graficas.py` (extiende la numeración local de la carpeta
   de 2 a 3 pasos — mismo patrón aditivo de las carpetas previas). Produce 2 PNG:
   - `grafica_composicion_final.png` — pastel con el peso de cada pipeline de origen dentro del archivo final: 438,357 (98.77%) NAC/RES==22 vs. 5,480 (1.23%) UM==22
   - `grafica_verificacion_integridad.png` — barras "filas analizadas" (443,837) = "filas únicas" (443,837), 0 duplicados — confirma visualmente la unión disjunta
3. **Verificación de coherencia numérica — 2 conflictos MENORES detectados,
   reportados al usuario y CORREGIDOS** (ambos internos al propio
   `reporte_concatenacion_final.md`, no entre carpetas):
   - **Redondeo de porcentajes:** el reporte indicaba 98.76% / 1.24% para la
     composición del archivo final, pero el cálculo preciso sobre las cifras
     absolutas ya verificadas (438,357 ÷ 443,837 y 5,480 ÷ 443,837) da
     98.77% / 1.23% — desfase de 0.01 pp en cada valor. Las cifras absolutas
     y su suma siempre fueron correctas; solo el redondeo del porcentaje
     difería. El script de gráficas ya usaba el valor recalculado (con
     `assert` que lo fija en 98.77% / 1.23%).
   - **Delta de memoria contradictorio dentro del mismo reporte:** la tabla
     del paso 2 decía "RAM final: 96 MB (delta: +29 MB)", pero el párrafo
     explicativo inmediato decía "el delta de **+211 MB** corresponde al
     crecimiento del set `seen_ids`" — dos valores de delta (+29 MB vs.
     +211 MB) que se contradecían entre sí en el mismo documento (de hecho,
     +211 MB era aritméticamente imposible junto a un "RAM final" de 96 MB,
     pues implicaría una RAM previa negativa). Probablemente un párrafo
     copiado de otra ejecución (p. ej. la de `general/`, que sí maneja ~21M
     de IDs) y no actualizado al transcribir esta tabla.

   **Ninguno de los dos conflictos afectaba cifras de negocio** (filas,
   duplicados, columnas, tiempos de ejecución) — eran discrepancias de
   redondeo/transcripción en métricas secundarias.
   **A solicitud explícita del usuario ("CORRIGE EL TEXTO DEL REPORTE
   ORIGINAL... y por ende el jerarquia.md"), ambas inconsistencias ya fueron
   corregidas directamente en `reporte_concatenacion_final.md`:**
   - §5 "Composición del archivo": `98.76% / 1.24%` → `98.77% / 1.23%`
   - §4 párrafo explicativo del delta de memoria: `+211 MB` → `+29 MB`
     (ahora consistente con la tabla y con "RAM final: 96 MB")
4. **`FINAL_CSV/final.md` creado y actualizado:** unifica los 2 scripts, el
   reporte (con ambos conflictos documentados en §5, incluyendo el detalle
   de la corrección aplicada a cada uno) y las 2 gráficas, con resumen
   ejecutivo (§7).

### ✅ Conflictos detectados, reportados al usuario y CORREGIDOS
A diferencia de las carpetas anteriores (donde la verificación no encontró
ningún conflicto), en `FINAL_CSV` **sí se detectaron dos inconsistencias
numéricas**, ambas **internas al propio `reporte_concatenacion_final.md`**
(no producto de mi análisis ni discrepancias entre carpetas):
1. Redondeo de porcentajes de composición: reporte decía 98.76%/1.24%,
   recálculo preciso da 98.77%/1.23% (desfase de 0.01 pp).
2. Delta de memoria contradictorio: la tabla decía +29 MB, el texto
   explicativo decía +211 MB, en el mismo documento.

Ninguno afectaba las cifras de negocio (filas, duplicados, columnas) ni la
validación contra el maestro — el dataset final (443,837 filas, 0
duplicados) permanece íntegro y correcto. Eran errores menores de
redondeo/transcripción en el reporte original. **El usuario solicitó
corregirlos y ya están aplicados** directamente en
`reporte_concatenacion_final.md` (ver `FINAL_CSV/final.md` §5 para el
detalle exacto de cada corrección).

### Revisión de coherencia de esta entrada contra `FINAL_CSV/final.md`
- ✅ Las entradas (438,357 + 5,480 = 443,837) empalman exactamente con la
  "suma post-dedup" validada contra el maestro en `nac_res_um_suma/final.md`
  §3 — sin huecos ni cifras nuevas.
- ✅ El resultado de "0 duplicados" confirma, a nivel de registro individual,
  la garantía lógica de unión disjunta ya razonada en `nac_res_um_suma/final.md`
  §1 — son dos niveles de evidencia (lógico y empírico) que se refuerzan sin
  redundancia: uno explica *por qué* no debería haber solapamiento, el otro
  *demuestra* que efectivamente no lo hay.
- ✅ Las 2 gráficas listadas en `final.md` §6 corresponden 1:1 con los PNG
  generados.
- ✅ Los 2 conflictos detectados estaban circunscritos al reporte de esta
  carpeta (no contradecían ninguna cifra de `nac_res_22`, `um_22` o
  `nac_res_um_suma`), quedaron documentados con su explicación causal más
  probable, y **ya fueron corregidos** en `reporte_concatenacion_final.md`
  a solicitud del usuario — no quedan como hallazgos sueltos ni como texto
  inconsistente en el reporte original.
- ✅ Sin información redundante: la "composición del archivo final" (98.77%
  NAC/RES vs. 1.23% UM) es un ángulo distinto de la "composición de la suma"
  ya graficada en `nac_res_um_suma` (que comparaba pre-dedup/post-dedup/maestro,
  no el peso relativo de cada pipeline dentro del archivo unido).

### Incoherencias de secuencia detectadas
Ninguna. `FINAL_CSV` ocupa, en efecto, el quinto lugar en
`secuencia_pipeline.md` — recibe directamente los productos finales de
`nac_res_22` y `um_22` (ya sumados y validados en `nac_res_um_suma`) y
produce el archivo consolidado definitivo del proyecto. El empalme de
443,837 registros es exacto en cascada desde `nac_res_um_suma` hasta aquí,
sin huecos, reprocesos ni discrepancias de universo de datos.

---

## 6. Carpeta `sequence` — ✅ Completado (2026-06-06)

> ⚠️ **Corrección de posición (2026-06-06):** esta entrada originalmente
> describía a `sequence` como "sexto y **último** eslabón" y cerraba el
> proceso de documentación aquí. Tras descubrir e incorporar `producto1`
> como séptima etapa (ver tabla "Orden de avance" y entrada §7), se corrige:
> `sequence` es el **sexto** eslabón, no el último — produce el dataset
> legible que `producto1` toma como entrada para generar el producto
> analítico final del proyecto.

**Posición en el pipeline:** sexto eslabón (penúltimo). Recibe el producto final
consolidado (`FINAL_CSV/COVID19MEXICO_entidad22_final.csv`, 443,837 filas · 43
columnas, códigos numéricos) y le aplica **14 pasos secuenciales e
incrementales** de reemplazo de catálogo (checkpoint-based), traduciendo los
códigos de la SSA a sus descripciones textuales oficiales y produciendo
`14_MUNICIPIO_RES_COMPLETO.csv` (443,837 filas — el mismo total, ni una fila
agregada o eliminada; solo se traducen valores de columna).

> ✅ **Empalme con la entrada anterior — confirmado.** El archivo de entrada
> de `sequence` (`COVID19MEXICO_entidad22_final.csv`, 443,837 filas) es
> exactamente el **producto final del proyecto** documentado en la entrada de
> `FINAL_CSV` (§"Producto final del proyecto") — sin huecos, reprocesos ni
> cifras nuevas que reconciliar.

### Trabajo realizado en este avance
1. **Análisis de contenido:** se revisó el script `replacements.py` (arquitectura
   de checkpoints incrementales: cada paso lee el CSV del anterior, transforma
   una columna/grupo y escribe un archivo nuevo registrado en
   `checkpoints.json`; tres tipos de paso — `column`, `columns`, `compound`) y
   su reporte autogenerado `reporte.md` (14 pasos documentados con tablas de
   reemplazo, valores sin mapeo y conclusiones causales).
2. **Gráficas generadas (faltaban — la carpeta no tenía ninguna):** se creó
   `sequence/paso2_graficas.py` (la carpeta solo tenía `replacements.py`,
   considerado implícitamente "paso 1"; el script de gráficas extiende la
   numeración local a 2 — mismo patrón aditivo de todas las carpetas previas).
   Produce 3 PNG:
   - `grafica_resumen_14_pasos.png` — barras horizontales (escala log) de los
     14 pasos por número de reemplazos, coloreadas verde (✅ 11 pasos sin
     valores inesperados) vs. rojo (⚠️ pasos 7, 8, 11 con valores sin mapeo) —
     total: 14,220,134 reemplazos sobre 443,837 filas
   - `grafica_patron_espejo_legacy_actual.png` — comparación de los 3 pasos
     con valores ⚠️ sin mapeo, evidenciando que los pasos 8
     (`RESULTADO_PCR`) y 11 (`CLASIFICACION_FINAL_FLU`) son **numéricamente
     idénticos** (4,825 `""` + 421,662 `"NA"` cada uno — mismas filas, mismo
     origen estructural)
   - `grafica_geografia_entidad_res.png` — panel doble: distribución de
     `ENTIDAD_RES` Querétaro (94.0% · 417,269) vs. resto del país (6.0% ·
     26,568), y desglose top-10 de entidades foráneas + resto agrupado
3. **Verificación de coherencia numérica:** se contrastó cada cifra graficada
   contra la tabla "Resumen" y las secciones de detalle de los pasos 7, 8, 11,
   12, 13 y 14 de `reporte.md`, con `assert` que comprueban: que los 14
   conteos de reemplazo suman 14,220,134; que exactamente 3 pasos tienen
   valores inesperados; que cada uno de los pasos 7/8/11 cumple
   `reemplazados + "" + "NA" == 443,837`; que los pasos 8 y 11 son idénticos;
   que `417,269 + 26,568 == 443,837`; y que el top-10 de entidades foráneas
   más el resto agrupado suma exactamente 26,568. **Resultado: sin
   conflictos** — todas las sumas, desgloses y patrones cuadran exactamente
   entre sí y con el total de 443,837 filas heredado de `FINAL_CSV/`.
4. **`sequence/final.md` creado:** unifica el script, el reporte (14 pasos,
   incluido el diagnóstico del patrón "espejo" legacy/actual en los pasos 7,
   8 y 11, y la triple coincidencia de 26,568 entre los pasos 12-14) y las 3
   gráficas, con resumen ejecutivo (§7) que cierra explícitamente el pipeline
   de datos del proyecto.

### Revisión de coherencia de esta entrada contra `sequence/final.md`
- ✅ El archivo de entrada (443,837 filas) empalma exactamente con el
  "producto final del proyecto" documentado en la entrada §5 (`FINAL_CSV`) —
  mismo nombre de archivo, mismas 443,837 filas, mismas 43 columnas.
- ✅ El total de filas se mantiene constante (443,837) a lo largo de los 14
  pasos — verificado en `final.md` §1, §3 y §7; los reemplazos transforman
  *valores de celda*, no agregan ni eliminan registros (aclarado
  explícitamente en `final.md` §3 para evitar confundir "14,220,134
  reemplazos" con un cambio en el número de filas).
- ✅ Las 3 gráficas listadas en `final.md` §6 corresponden 1:1 con los PNG
  generados y con los pasos 7/8/11 (patrón espejo) y 12-14 (geografía).
- ✅ Sin información redundante: el patrón legacy/actual (esquema 40→42
  columnas, 2020-2023 vs. 2024-2026) ya apareció en `general/final.md` —pero
  allí describe el *quiebre estructural de encabezados*, mientras que aquí
  describe su *efecto observable en columnas específicas* (RESULTADO_LAB,
  RESULTADO_PCR, CLASIFICACION_FINAL_FLU) que no existían en uno u otro
  esquema. Son dos ángulos complementarios del mismo fenómeno, documentados
  en los lugares donde cada uno se manifiesta — no una repetición.
- ✅ Sin conflictos detectados en esta carpeta — a diferencia de `FINAL_CSV`
  (única carpeta del proceso con inconsistencias internas), todas las cifras
  de `sequence/reporte.md` resultaron mutuamente consistentes y verificables
  mediante `assert`.

### Incoherencias de secuencia detectadas
Ninguna **en el flujo de datos en sí**: `sequence` ocupa, en efecto, el sexto
lugar en `secuencia_pipeline.md` — recibe directamente el producto final
consolidado de `FINAL_CSV` y produce su versión legible para análisis y
reporte, sin alterar el universo de 443,837 filas heredado desde
`nac_res_um_suma`.

> ⚠️ **Pero sí se detectó una incoherencia documental** (no de datos): al
> completar esta entrada se declaró —de forma **prematura**— que `sequence`
> era el "último eslabón" y se redactó un cierre de extremo a extremo basado
> en 6 carpetas. Esa declaración resultó **incorrecta**: existe una séptima
> carpeta, `producto1`, que continúa el pipeline a partir de
> `sequence/14_MUNICIPIO_RES_COMPLETO.csv` y que no estaba registrada en
> `secuencia_pipeline.md`. El hallazgo se reportó al usuario de inmediato (tal
> como exige el protocolo de este archivo ante incoherencias de secuencia),
> quien confirmó que `producto1` es la verdadera séptima y última etapa. La
> sección de cierre fue **reescrita por completo** — ver más abajo — y esta
> entrada ya no describe a `sequence` como el final del pipeline (corrección
> aplicada también en su encabezado, arriba).

---

## 7. Carpeta `producto1` — ✅ Completado (2026-06-06)

> ⚠️ **Carpeta descubierta fuera de secuencia — incoherencia reportada y
> resuelta.** `producto1` no aparecía en `secuencia_pipeline.md` cuando se
> recibió la instrucción de documentarla; se descubrió que continúa
> directamente el trabajo de `sequence` (su `reporte.md` declara
> explícitamente *"Ruta original: `sequence/14_MUNICIPIO_RES_COMPLETO.csv`"*).
> Esto contradecía el cierre que ya se había redactado al completar `sequence`
> (que la declaraba "última etapa"). Se **detuvo el avance, se reportó la
> incoherencia al usuario** con evidencia concreta (ruta de entrada del
> reporte, ausencia en `secuencia_pipeline.md`) y se preguntó cómo
> proceder. **El usuario confirmó: "Es la 7ª y última etapa (después de
> sequence)"** — por lo que se (1) agregó la sección "## Carpeta `producto1`"
> a `secuencia_pipeline.md`, (2) se corrigió el encabezado de la entrada de
> `sequence` (arriba) y (3) se reescribe a continuación el cierre de extremo a
> extremo para cubrir las 7 carpetas reales del pipeline.

**Posición en el pipeline:** séptimo y verdadero último eslabón. Recibe el
producto legible final de `sequence` (`14_MUNICIPIO_RES_COMPLETO.csv`,
443,837 filas · 43 columnas, descripciones textuales) y lo convierte, mediante
4 transformaciones documentadas de forma manual e incremental, en el
**producto analítico final del proyecto**:
`14_MUNICIPIO_RES_COMPLETO_DIAS.csv` (443,837 filas · 44 columnas).

> ✅ **Empalme con la entrada anterior — confirmado.** El archivo de entrada
> de `producto1` (`14_MUNICIPIO_RES_COMPLETO.csv`, 443,837 filas · 43
> columnas) es exactamente el **producto final legible** documentado como
> salida de `sequence` en la entrada §6 — mismo nombre de archivo, mismas
> 443,837 filas, mismas 43 columnas. Sin huecos ni cifras nuevas que
> reconciliar.

### Trabajo realizado en este avance
1. **Análisis de contenido:** se revisó el script `calcular_tasa_mortalidad.py`
   (único script preexistente — cubre el Cambio 4) y el reporte `reporte.md`,
   que documenta **4 Cambios de forma manual e incremental** (a diferencia de
   `sequence`, que usa un script con arquitectura de checkpoints): (1)
   eliminación de columnas administrativas (`FECHA_ACTUALIZACION`,
   `ID_REGISTRO`; 43→41 cols), (2) 3 columnas derivadas de intervalos de días
   (`Días sin atención`, `Días contagio`, `Días atención`; 41→44 cols), (3)
   totales de defunciones por año (9,732 registros 2020-2026) y (4) tasa de
   mortalidad 2020 general/hombres/mujeres. Se verificó que el CSV final
   (`14_MUNICIPIO_RES_COMPLETO_DIAS.csv`) tiene exactamente 44 columnas
   terminando en las 3 columnas derivadas — coincide exactamente con lo
   documentado, sin discrepancias de estructura.
2. **Gráficas generadas (faltaban — la carpeta no tenía ninguna):** se creó
   `producto1/paso2_graficas.py` (la carpeta solo tenía
   `calcular_tasa_mortalidad.py`, considerado implícitamente "paso 1"; el
   script de gráficas extiende la numeración local a 2 — mismo patrón aditivo
   de todas las carpetas previas). Produce 3 PNG:
   - `grafica_defunciones_por_anio.png` — barras de defunciones 2020-2026
     (azul = esquema legacy 2020-2023, naranja = esquema actual 2024-2026),
     con anotación de que 2020+2021 concentran ≈79% del total (7,720 de 9,732)
   - `grafica_cobertura_columnas_dias.png` — barras apiladas verde/gris
     comparando cobertura "calculado" vs. "`null`" de las 3 columnas
     derivadas: `Días sin atención` cubre el 100% (443,837), mientras
     `Días contagio`/`Días atención` cubren solo 9,732 (2.19%, dependientes
     de `FECHA_DEF`)
   - `grafica_tasa_mortalidad_2020.png` — panel doble: tasas de mortalidad
     2020 por grupo (1.1505‰ general, 1.5257‰ hombres, 0.7923‰ mujeres, con
     anotación de la razón ≈1.93× hombres/mujeres) y, a la derecha,
     defunciones vs. población en escala logarítmica (numerador/denominador)
3. **Verificación de coherencia numérica:** se contrastó cada cifra graficada
   contra las tablas de los Cambios 2, 3 y 4 de `reporte.md`, con `assert`
   que comprueban: que el total de defunciones por año suma 9,732 y que
   2020+2021 ≈ 79%; que cada par calculado/nulo de las 3 columnas derivadas
   suma exactamente 443,837 y que `Días sin atención` cubre el 100%; que las
   tasas recalculadas (`defunciones/población × 1000`) coinciden EXACTAMENTE
   con las documentadas (1.1505‰ / 1.5257‰ / 0.7923‰); y las identidades
   aritméticas hombres+mujeres=general tanto en defunciones (1,765+960=2,725)
   como en población (1,156,820+1,211,647=2,368,467). **Resultado: sin
   conflictos** — todas las cifras graficadas cuadran exactamente con
   `reporte.md` y entre sí. (Nota: a diferencia de `FINAL_CSV`, donde sí se
   detectaron 2 inconsistencias internas del reporte, aquí el reporte resultó
   completamente consistente — ningún recálculo ni redondeo problemático.)
4. **Iteración visual de las 3 gráficas:** se generaron, revisaron
   visualmente y corrigieron 3 problemas de layout antes de considerarlas
   finales: (a) en `grafica_defunciones_por_anio`, la anotación "2020+2021 =
   7,720" se solapaba con la etiqueta "4,518" de la barra 2021 — se reposicionó
   a una zona vacía del lienzo; (b) en `grafica_cobertura_columnas_dias`, el
   título se recortaba en el borde derecho de la figura y la leyenda colisionaba
   con la anotación "434,105 (97.81%)" — se acortó el título a 3 líneas y se
   movió la leyenda debajo del gráfico (`bbox_to_anchor`, `ncol=2`); (c) en
   `grafica_tasa_mortalidad_2020`, la leyenda "upper right" se solapaba con las
   etiquetas numéricas de población (1,156,820 / 1,211,647) — se reubicó debajo
   del panel derecho.
5. **`producto1/final.md` creado:** unifica el script
   `calcular_tasa_mortalidad.py`, los 4 Cambios documentados en `reporte.md`
   (incluida la decisión metodológica de coherencia `ENTIDAD_RES` entre
   numerador y denominador del Cambio 4) y las 3 gráficas, con resumen
   ejecutivo (§7) que cierra explícitamente —ahora sí, de forma correcta— el
   pipeline de datos del proyecto.

### Revisión de coherencia de esta entrada contra `producto1/final.md`
- ✅ El archivo de entrada (443,837 filas · 43 cols) empalma exactamente con
  el "producto final legible" documentado como salida de `sequence` en la
  entrada §6 — mismo nombre de archivo, mismo total de filas y columnas.
- ✅ El total de filas se mantiene constante (443,837) a lo largo de los 4
  Cambios — verificado en `final.md` §1 y §7; las transformaciones eliminan/
  agregan *columnas* y calculan *análisis*, nunca alteran el universo de
  registros (mismo patrón de invariancia documentado en `sequence`,
  `FINAL_CSV` y `nac_res_um_suma`).
- ✅ Las 3 gráficas listadas en `final.md` §6 corresponden 1:1 con los PNG
  generados y con los Cambios 2, 3 y 4 del reporte.
- ✅ Sin información redundante: aunque el patrón de color legacy/actual
  (azul 2020-2023, naranja 2024-2026) reaparece aquí (gráfica 1), es la misma
  convención visual ya usada en `general` y `sequence` —no una repetición de
  contenido sino consistencia deliberada de estilo entre gráficas del proyecto—
  y la cifra que ilustra (concentración de defunciones en 2020-2021) es un
  ángulo de análisis nuevo, no presente en ninguna carpeta anterior.
- ✅ Sin conflictos detectados en el contenido propio de esta carpeta — a
  diferencia de `FINAL_CSV` (única carpeta con inconsistencias internas en su
  reporte), todas las cifras de `producto1/reporte.md` resultaron mutuamente
  consistentes y verificables mediante `assert`.

### Incoherencias de secuencia detectadas
**Sí — la incoherencia más significativa de todo el proceso de
documentación**, ya descrita en el recuadro de apertura de esta entrada y en
la corrección aplicada a la entrada de `sequence`: `producto1` es una séptima
etapa real del pipeline de datos (continúa directamente el trabajo de
`sequence`) que **no estaba registrada** en `secuencia_pipeline.md`, y cuya
existencia invalidaba el cierre de documentación que ya se había redactado.
Se reportó de inmediato al usuario, quien confirmó la posición correcta
("7ª y última etapa, después de sequence"), permitiendo: (1) completar
`secuencia_pipeline.md` con la etapa faltante, (2) corregir la entrada de
`sequence` para que ya no se autodeclare "última", y (3) reescribir el cierre
de extremo a extremo —a continuación— con el pipeline real de 7 etapas. Sin
esta verificación, el proyecto habría quedado documentado con un final
incompleto y una carpeta entera (con su CSV de 44 columnas, su análisis de
mortalidad y sus gráficas) fuera del registro oficial del pipeline.

---

## Revisión final de extremo a extremo — cierre del proceso de documentación

> ⚠️ **Esta sección reemplaza por completo una versión anterior** que, al
> completarse la entrada de `sequence`, declaró —de forma **prematura**— el
> cierre del proceso con solo 6 carpetas. Esa versión quedó invalidada al
> descubrirse que `producto1` es una séptima etapa real del pipeline (ver
> entrada §7 y la nota de corrección en la entrada §6). La versión anterior
> **no aparece tachada ni conservada**: se sustituye íntegramente por esta,
> para no dejar en el archivo un cierre que el propio archivo documenta como
> incorrecto — eso sería en sí mismo una redundancia/contradicción documental,
> justo lo que esta sección existe para prevenir.

Con `producto1` completada, las **7 entradas** de este archivo cubren la
totalidad real del pipeline descrito en `secuencia_pipeline.md`. Esta sección
es el repaso conjunto de las 7 entradas para confirmar secuencia, ausencia de
huecos y ausencia de redundancias — la revisión de cierre genuina del proceso
de documentación.

### 1. La secuencia es coherente y no tiene huecos
El universo de datos se rastrea sin discontinuidades, empalme por empalme
(cada uno verificado explícitamente al avanzar — ver las notas "✅ Empalme /
predicción confirmada" en las entradas 2 a 7):

```
20,924,988  (general — entrada CSV_ORIGINALES y salida CSV_DEDUPLICADOS, 0 eliminados)
     │
     ├──► 444,278  (nac_res_22 — filtrado, rama 1)
     └──►   5,710  (um_22 — filtrado, rama 2 paralela)
                          │
                          ▼
              449,988 = 444,278 + 5,710  (nac_res_um_suma — suma pre-dedup)
                          │
     ┌────────────────────┴────────────────────┐
     ▼                                          ▼
438,357  (nac_res_22 — dedup final)     5,480  (um_22 — dedup final)
     └────────────────────┬────────────────────┘
                          ▼
       443,837 = 438,357 + 5,480 = MAESTRO  (nac_res_um_suma — convergencia validada, diferencia = 0)
                          │
                          ▼
       443,837  (FINAL_CSV — concatenación + verificación de 0 duplicados)
                          │
                          ▼
       443,837  (sequence — 14 pasos de traducción de catálogo · 43 cols, mismo total, sin alterar filas)
                          │
                          ▼
       443,837  (producto1 — 4 Cambios: −2 cols admin., +3 cols derivadas de fechas,
                  análisis de defunciones y tasa de mortalidad · 44 cols ·
                  PRODUCTO ANALÍTICO FINAL DEL PROYECTO)
```

No se detectó ningún hueco, reproceso ni universo de datos divergente entre
entradas — cada carpeta retoma exactamente el producto documentado como
salida de la anterior (o, en el caso de `um_22`, el mismo punto de partida
que su rama paralela `nac_res_22`). El total de 443,837 filas se mantiene
**invariable** desde `nac_res_um_suma` (convergencia validada contra el
maestro) hasta el producto analítico final de `producto1` — tres carpetas
(`FINAL_CSV`, `sequence`, `producto1`) transforman exclusivamente columnas y
valores, nunca el universo de registros.

### 2. Sin redundancias documentales
- El único **riesgo** de redundancia detectado durante el proceso (la
  validación cruzada de `nac_res_22` generada físicamente en los reportes de
  `um_22`) fue resuelto de forma explícita: se documentó en una sola
  ubicación (`um_22/final.md` §4) con referencia cruzada en ambos sentidos —
  ver entrada 3, "Decisión de documentación importante".
- Las cifras de duplicados cross-año (5,921 en NAC/RES, 230 en UM==22)
  reaparecen en 3 entradas (`nac_res_22`, `um_22`, `nac_res_um_suma`) —
  siempre como **referencia cruzada con el mismo valor y la misma explicación
  causal** (re-publicaciones de la SSA concentradas en el archivo 2026), nunca
  como repetición ciega de un análisis ya cerrado.
- El patrón legacy/actual (esquema 40→42 columnas, 2020-2023 vs. 2024-2026,
  `COLOR_LEGACY`=azul / `COLOR_ACTUAL`=naranja) aparece en `general` (quiebre
  estructural de encabezados), en `sequence` (su efecto en columnas
  específicas que no existían en uno u otro esquema) y en `producto1`
  (concentración de defunciones en los años legacy 2020-2021, ≈79% del
  total) — tres ángulos complementarios de un mismo fenómeno estructural,
  documentados donde cada uno se manifiesta, nunca como repetición de
  contenido.
- **20 gráficas generadas en total** (3 + 3 + 3 + 3 + 2 + 3 + 3, una serie
  por cada carpeta), ninguna duplicada en contenido ni propósito — cada una
  visualiza un ángulo distinto de los datos, con su procedencia y `assert`
  de verificación documentados en su `final.md` correspondiente.
- La sección de cierre anterior (que declaraba a `sequence` como última
  etapa) fue **reemplazada, no conservada en paralelo** — evitando que
  quedaran dos versiones contradictorias del mismo resumen ejecutivo
  conviviendo en el archivo.

### 3. Conflictos detectados durante todo el proceso
De las **7 carpetas** recorridas, **solo una** —`FINAL_CSV`— presentó
inconsistencias numéricas: 2 conflictos menores, ambos **internos al propio**
`reporte_concatenacion_final.md` (no entre carpetas ni producto de un
recálculo divergente): un desfase de redondeo de 0.01 pp en los porcentajes
de composición (98.76%/1.24% vs. el correcto 98.77%/1.23%) y un delta de
memoria contradictorio dentro del mismo documento (+29 MB en la tabla vs.
+211 MB en el texto explicativo, este último aritméticamente imposible). Ambos
fueron **reportados al usuario y, a su solicitud explícita, corregidos
directamente** en el reporte original (ver entrada 5, §"Conflictos
detectados, reportados al usuario y CORREGIDOS"). Las 6 carpetas restantes
(`general`, `nac_res_22`, `um_22`, `nac_res_um_suma`, `sequence`, `producto1`)
no presentaron ningún conflicto numérico: todas las cifras graficadas
cuadraron exactamente contra sus reportes fuente, entre sí y contra el
"maestro" externo.

Adicionalmente, se detectó **un conflicto de naturaleza distinta — de
secuencia/estructura, no numérico**: la ausencia de `producto1` en
`secuencia_pipeline.md` y la consecuente declaración prematura del cierre del
proceso al completar `sequence` (ver §4 y la entrada §7 para el detalle
completo). A diferencia de los conflictos de `FINAL_CSV` (cifras dentro de un
reporte), este afectaba la **arquitectura misma de la documentación** — y,
igual que aquellos, fue detectado, reportado de inmediato al usuario y
corregido en su totalidad antes de cerrar el proceso.

### 4. Cierre del proceso de documentación
El proceso queda **completo, con una corrección de rumbo documentada**: las
7 carpetas reales del pipeline (`general` → `nac_res_22` + `um_22` →
`nac_res_um_suma` → `FINAL_CSV` → `sequence` → `producto1`) cuentan cada una
con su `final.md` de síntesis, sus gráficas verificadas mediante `assert`
contra cifras ya publicadas, y su entrada correspondiente en este archivo —
formando una secuencia **coherente, sin huecos ni redundancias**, verificada
empalme por empalme.

La corrección de rumbo —el hallazgo de `producto1` como séptima etapa no
registrada, ocurrido justo después de haber declarado el cierre con 6
carpetas— es en sí misma evidencia de que el protocolo de este archivo
("si encontramos incoherencias en cuanto a la secuencia, hazmelo saber")
**funciona como salvaguarda real**: detuvo un cierre incorrecto antes de que
se propagara al reporte completo generado por IA, y permitió reestructurar
`secuencia_pipeline.md`, la entrada de `sequence` y esta sección de cierre
para reflejar el pipeline verdadero. El proyecto queda ahora **listo y
verificado de extremo a extremo** —desde los 20,924,988 registros nacionales
originales hasta el producto analítico final de 443,837 filas × 44 columnas
de la entidad 22 (Querétaro)— para servir como insumo único a la generación
del reporte completo del proyecto por IA.
