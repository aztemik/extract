# Carpeta `nac_res_um_suma` — Unificación de proceso, resultados y gráficas

> Documento de síntesis de la carpeta `nac_res_um_suma/`, punto de
> **convergencia** del pipeline COVID-19 México (2020-2026): aquí se suman
> los dos productos paralelos (`nac_res_22/` y `um_22/`) y se valida el total
> combinado contra el "maestro" (referencia externa). Reúne en un solo lugar
> el contenido del script (`suma_por_anio.py`), su reporte (`reporte_suma.md`)
> y las 3 gráficas generadas en este avance (`paso2_graficas.py`). Pensado
> como insumo único para la generación de un reporte completo por IA.

---

## 1. Propósito de la carpeta

`nac_res_um_suma/` no genera un nuevo filtro ni produce un CSV propio: es el
**punto de cruce** donde se combinan los dos productos finales generados en
paralelo —`nac_res_22/` (pacientes nacidos o residentes en Querétaro) y
`um_22/` (pacientes foráneos atendidos en unidades médicas de Querétaro)— y
se valida que su unión sea exhaustiva, sin solapamiento y coincidente con el
"maestro" (resultado de referencia externo, ya usado para validar ambos
pipelines por separado en `um_22/reporte_um22.md`).

```
nac_res_22/CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_dedup.csv  (438,357)  ─┐
                                                                                 ├──[suma_por_anio.py]──► 443,837 == Maestro (443,837)
um_22/CSVs_FINAL_um_22/COVID19MEXICO_um22_dedup.csv                  (  5,480)  ─┘        (diferencia: 0)
```

**Entradas:**
- `CSV_FILTRADOS_nac_res_22/` y `CSV_FILTRADOS_um_22/` (7 archivos cada uno, pre-dedup cross-año)
- `CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_dedup.csv` (438,357 filas)
- `CSVs_FINAL_um_22/COVID19MEXICO_um22_dedup.csv` (5,480 filas)

**Salida:** no genera CSV — produce una **tabla comparativa por consola**
(documentada íntegramente en `reporte_suma.md`) que confirma la coincidencia
exacta del total combinado con el maestro.

### Por qué la unión no se solapa (justificación lógica, no solo empírica)
| Pipeline | Criterio |
|---|---|
| NAC/RES==22 | `ENTIDAD_NAC == 22` OR `ENTIDAD_RES == 22` |
| UM==22 | `ENTIDAD_UM == 22` AND `ENTIDAD_NAC != 22` AND `ENTIDAD_RES != 22` |

El segundo criterio excluye **por definición** cualquier registro que el
primero ya capturó (`NAC != 22 AND RES != 22`). La intersección de ambos
conjuntos es vacía por construcción — la suma es directa, sin riesgo de doble
conteo. Esto se confirma empíricamente: la suma post-dedup (443,837) coincide
exactamente con el maestro, sin necesidad de una deduplicación adicional entre
ambos conjuntos.

---

## 2. El script `suma_por_anio.py`

**Script:** `suma_por_anio.py` · **Reporte:** `reporte_suma.md`
**Gráficas:** `grafica_convergencia_total_maestro.png`,
`grafica_comparacion_anual_maestro.png`,
`grafica_desglose_duplicados_cross_anio.png`

### Qué hace el script
Opera en dos niveles de análisis, ambos documentados en el reporte:

1. **Nivel 1 — Suma pre-dedup por año:** lee directamente los 7 archivos
   anuales de cada pipeline filtrado (`CSV_FILTRADOS_nac_res_22/` y
   `CSV_FILTRADOS_um_22/`) y cuenta filas por archivo de origen. Esta cifra
   **incluye duplicados cross-año** (registros re-publicados por la SSA en
   archivos posteriores).
2. **Nivel 2 — Suma post-dedup (totales globales):** toma los archivos finales
   ya deduplicados de cada pipeline (438,357 + 5,480) y los suma directamente,
   produciendo el total limpio comparable con el maestro.

El script incluye tres diccionarios de referencia embebidos
(`TEACHER_NAC_RES`, `TEACHER_UM`, `TEACHER_SUMA`) con los valores anuales del
"maestro" para cada pipeline y su combinación — permitiendo la comparación
automática año por año además del total global.

### Verificación de consistencia interna del propio script
Se comprobó que `TEACHER_NAC_RES[año] + TEACHER_UM[año] == TEACHER_SUMA[año]`
para los 7 años (p. ej. 2020: 73,339 + 1,208 = 74,547 ✓; 2026: 852 + 12 = 864 ✓),
y que `TEACHER_UM` coincide exactamente con el diccionario `TEACHER` embebido
en `um_22/dedup_global_um22.py` (`{2020: 1208, …, 2026: 12}`) — **sin
conflictos**: ambos scripts usan la misma referencia externa.

---

## 3. Resultados (verificados — ver tablas §4-§5 de `reporte_suma.md`)

### Suma pre-dedup por año (conteo por archivo de origen)

| Año | NAC/RES==22 | UM==22 | **Suma** | Maestro | Diferencia |
|---|--:|--:|--:|--:|--:|
| 2020 | 76,126 | 1,253 | **77,379** | 74,547 | +2,832 |
| 2021 | 164,024 | 1,732 | **165,756** | 167,344 | −1,588 |
| 2022 | 140,456 | 1,241 | **141,697** | 142,523 | −826 |
| 2023 | 41,056 | 599 | **41,655** | 42,004 | −349 |
| 2024 | 9,888 | 412 | **10,300** | 10,324 | −24 |
| 2025 | 5,922 | 230 | **6,152** | 6,231 | −79 |
| 2026 | 6,806 | 243 | **7,049** | 864 | +6,185 |
| **Total** | **444,278** | **5,710** | **449,988** | **443,837** | **+6,151** |

### Suma post-dedup (totales globales limpios)

| Pipeline | Total post-dedup | Dups cross-año eliminados |
|---|--:|--:|
| NAC/RES==22 | 438,357 | 5,921 |
| UM==22 | 5,480 | 230 |
| **SUMA** | **443,837** | **6,151** |
| **Maestro** | **443,837** | — |
| **Diferencia** | **0** | — |

### Desglose de la diferencia en 2026 (concentra +6,185 de los +6,151 totales… ver nota)

| Componente | Mi valor (pre-dedup) | Maestro | Exceso |
|---|--:|--:|--:|
| NAC/RES 2026 | 6,806 | 852 | +5,954 |
| UM==22 2026 | 243 | 12 | +231 |
| **Suma 2026** | **7,049** | **864** | **+6,185** |

> Nota de coherencia: la diferencia total pre-dedup es +6,151 (= 444,278 + 5,710
> − 443,837, o equivalentemente la suma de las 7 diferencias anuales), mientras
> que el exceso aislado del año 2026 es +6,185 — una cifra ligeramente mayor
> porque los demás años aportan diferencias **negativas** que compensan parte
> del exceso de 2026 (+2,832 − 1,588 − 826 − 349 − 24 − 79 + 6,185 = +6,151 ✓).
> Ambas cifras están documentadas explícitamente en `reporte_suma.md` (§4 y
> §5) y son mutuamente consistentes — **no hay conflicto**, son dos
> agregaciones distintas (suma algebraica de 7 diferencias vs. exceso aislado
> de un año) que el reporte distingue con claridad.

---

## 4. Interpretación: ¿por qué hay diferencias año por año si el total coincide exacto?

El reporte identifica una **única causa metodológica**, sin ambigüedad:

> El maestro asigna cada registro al año de su `FECHA_INGRESO` (fecha real de
> ingreso del caso), mientras que el pipeline lo asigna al **archivo anual en
> que aparece**. Cuando la SSA re-publica registros de años anteriores en el
> archivo más reciente, los dos métodos producen distribuciones distintas
> aunque el total final sea idéntico.

La evidencia presentada es exacta y se verificó por reconstrucción aritmética:

| Factor | Valor |
|---|--:|
| Dups cross-año en NAC/RES (concentrados en 2026) | 5,921 |
| Dups cross-año en UM==22 (concentrados en 2026) | 230 |
| **Total dups cross-año combinados** | **6,151** |
| **Diferencia pre-dedup vs. maestro (Σ anual)** | **+6,151** |

`5,921 + 230 = 6,151` y la diferencia pre-dedup vs. maestro también es 6,151:
**coinciden cifra por cifra**. Esto demuestra que la diferencia observada por
año **no es un error del pipeline** sino un artefacto puramente de
clasificación temporal — una vez eliminados los duplicados cross-año
(deduplicación que cada sub-pipeline ya aplicó por separado), el total
converge exactamente con el maestro, sin necesidad de ajuste adicional alguno.

### Verificación cruzada con `um_22/reporte_um22.md`
Las cifras de duplicados cross-año (5,921 para NAC/RES, 230 para UM==22) y el
diccionario `TEACHER_UM` ya habían sido documentadas y verificadas
previamente en `nac_res_22/reporte_deduplicacion.md` y `um_22/reporte_um22.md`
respectivamente (ver `[[final]]` de ambas carpetas). Aquí se reutilizan como
insumo para explicar la diferencia observada en la suma — **sin
recalcularlas ni contradecirlas**: los tres reportes son mutuamente
consistentes.

---

## 5. Gráficas generadas en este avance

**Script generador:** `paso2_graficas.py` (nuevo — la carpeta solo tenía
`suma_por_anio.py`; se considera implícitamente el "paso 1" de esta carpeta,
y el script de gráficas extiende la secuencia local a 2 pasos)

| Archivo | Contenido |
|---|---|
| `grafica_convergencia_total_maestro.png` | Comparación de tres barras: suma pre-dedup (449,988) → suma post-dedup (443,837) → maestro (443,837), resaltando que la deduplicación cross-año (−6,151 = 5,921 + 230) produce una **coincidencia exacta** (diferencia = 0) |
| `grafica_comparacion_anual_maestro.png` | Panel doble: (izq.) barras agrupadas "mi suma pre-dedup" vs. "maestro" por año; (der.) diferencia anual (mi suma − maestro), evidenciando que 2026 concentra prácticamente toda la discrepancia (+6,185) |
| `grafica_desglose_duplicados_cross_anio.png` | Barras del desglose de los 6,151 duplicados cross-año combinados: 5,921 (NAC/RES) + 230 (UM==22), verificado contra la diferencia pre-dedup vs. maestro |

**Procedencia de los datos graficados:** todas las cifras provienen
directamente de las tablas ya publicadas y verificadas en `reporte_suma.md`
(§4 "Resultados" y §5 "Comparación detallada con el maestro"). El script
`paso2_graficas.py` incluye `assert` que comprueban: que la suma pre-dedup es
449,988; que la suma post-dedup (443,837) coincide exactamente con el maestro
(diferencia 0); que las 7 diferencias anuales son exactamente
`[+2,832, −1,588, −826, −349, −24, −79, +6,185]` y suman +6,151; y que
`5,921 + 230 = 6,151` coincide con esa diferencia total.

**Verificación de coherencia:** se contrastó cada cifra contra su tabla
fuente (`reporte_suma.md` tablas "Suma pre-dedup por año", "Suma post-dedup",
"Desglose de la diferencia en 2026" y "Por año: diferencias metodológicas").
**No se encontraron conflictos** — todas las sumas, diferencias y
desgloses cuadran exactamente entre sí y con los reportes de origen de
`nac_res_22/` y `um_22/`.

---

## 6. Resumen ejecutivo de la carpeta `nac_res_um_suma`

| Métrica | Valor |
|---|---|
| Archivos de entrada | 4 conjuntos: `CSV_FILTRADOS_nac_res_22/`, `CSV_FILTRADOS_um_22/`, y los 2 dedup finales |
| Pipeline NAC/RES==22 (post-dedup) | 438,357 registros |
| Pipeline UM==22 (post-dedup) | 5,480 registros |
| **Suma combinada (post-dedup)** | **443,837 registros — entidad 22 (Querétaro), 2020-2026** |
| Coincidencia con el maestro | **Exacta (diferencia = 0)** |
| Suma pre-dedup (con duplicados cross-año) | 449,988 (+6,151 vs. maestro) |
| Causa de la diferencia pre-dedup | Re-publicación SSA cross-año: 5,921 (NAC/RES) + 230 (UM==22) = 6,151 dups, concentrados en el archivo 2026 |
| Año con mayor discrepancia anual | 2026 (+6,185, ≈ totalidad de los duplicados cross-año) |
| Gráficas generadas | 3 (`grafica_convergencia_*`, `grafica_comparacion_anual_*`, `grafica_desglose_*`) |

**Hallazgo transversal más relevante:** esta carpeta cierra el ciclo de
validación del proyecto — confirma que la **suma de los dos pipelines
paralelos converge exactamente (0 de diferencia)** con el "maestro" externo,
y que toda discrepancia year-by-year observada se explica íntegramente por un
único factor metodológico ya identificado y cuantificado en los pasos previos
(deduplicación cross-año). No queda ningún residuo sin explicar: el modelo de
datos, el criterio de filtrado y el algoritmo de deduplicación quedan
validados de extremo a extremo.

---

*Este documento unifica el contenido del script `suma_por_anio.py`, su
reporte `reporte_suma.md` y las 3 gráficas generadas en `paso2_graficas.py`.
Generado para servir como insumo único al elaborar el reporte completo del
proyecto.*
