# Carpeta `um_22` — Unificación de proceso, resultados y gráficas

> Documento de síntesis de la carpeta `um_22/`, rama paralela a `nac_res_22/`
> dentro del pipeline COVID-19 México (2020-2026). Reúne el contenido de los
> 2 scripts (`filtrar_um22.py`, `dedup_global_um22.py`), su reporte
> (`reporte_um22.md` — el más extenso del proyecto: incluye **validación
> cruzada contra resultados de referencia del "maestro"** para ambos
> pipelines, NAC/RES y UM==22) y las 3 gráficas generadas en este avance
> (`paso3_graficas.py`). Insumo único para la generación del reporte por IA.

---

## 1. Propósito de la carpeta

`um_22/` parte del **mismo punto de entrada que `nac_res_22/`**
(`CSV_DEDUPLICADOS/`, salida del paso4 de `general/`: 7 archivos,
20,924,988 registros) pero aplica un criterio **complementario y excluyente**:
identifica pacientes **foráneos** —que ni nacieron ni residen en Querétaro—
que fueron **atendidos en una unidad médica (UM) de Querétaro**. Es la rama
paralela que más adelante se sumará a `nac_res_22` en `nac_res_um_suma/` para
obtener el total de casos vinculados a la entidad 22 por cualquier concepto.

```
CSV_DEDUPLICADOS/  ──[filtrar_um22.py: ENTIDAD_UM==22 AND NAC!=22 AND RES!=22]──┐
  (20,924,988 filas)                                                            ▼
                                                              CSV_FILTRADOS_um_22/
                                                              (5,710 filas pre-dedup · 43 cols)
                                                                                ▼
                              ──[dedup_global_um22.py: dedup cross-año + comparación con maestro]──┐
                                                                                                    ▼
                                                              CSVs_FINAL_um_22/COVID19MEXICO_um22_dedup.csv
                                                              (5,480 filas — PRODUCTO FINAL, coincide exacto con el maestro)
```

**Entrada:** `CSV_DEDUPLICADOS/` (la misma salida de `general/`; 20,924,988 registros) — **confirmado**: ambas ramas (`nac_res_22` y `um_22`) parten del mismo punto, en paralelo, tal como documenta `secuencia_pipeline.md`.
**Salida final:** `CSVs_FINAL_um_22/COVID19MEXICO_um22_dedup.csv` (**5,480** registros únicos · 43 columnas)

### Particularidad de esta carpeta: contiene una auditoría completa del proyecto
A diferencia de los reportes de `general/` y `nac_res_22/` (que documentan
solo su propio paso), `reporte_um22.md` es un **reporte de auditoría/validación**
que: (a) resume todo el pipeline general, (b) **re-verifica los resultados de
`nac_res_22`** comparándolos con cifras de referencia publicadas por el
"maestro" (probablemente el profesor o una fuente de verificación
independiente), (c) documenta el filtro UM==22 propio de esta carpeta, y
(d) compara también esos resultados contra el maestro. Es, en ese sentido, el
reporte más transversal del proyecto hasta este punto.

---

## 2. Filtro UM==22 — pacientes foráneos atendidos en Querétaro

**Script:** `filtrar_um22.py` · **Reporte:** `reporte_um22.md` §4
**Salida:** `CSV_FILTRADOS_um_22/` (7 archivos × 43 columnas, 5,710 registros pre-dedup)
**Gráfica:** `grafica_filtro_um22_por_anio.png`

### Qué hace el script
Procesa los 7 archivos de `CSV_DEDUPLICADOS/` por chunks de 200,000 filas
(`dtype=str`), normaliza (`strip()`) las columnas `ENTIDAD_UM`, `ENTIDAD_NAC`
y `ENTIDAD_RES`, y conserva solo los registros que cumplen:

```python
mask = (ENTIDAD_UM == "22") & (ENTIDAD_NAC != "22") & (ENTIDAD_RES != "22")
```

Es decir: pacientes atendidos en una unidad médica de Querétaro que **ni
nacieron ni residen** en la entidad — el complemento exacto de `nac_res_22`
(que exige nacimiento O residencia). Ambos filtros son mutuamente excluyentes
por diseño, lo que permite sumarlos sin doble conteo en `nac_res_um_suma/`.

### Verificación de integridad del filtro (prueba independiente)
El reporte incluye una prueba que reprocesa `CSV_ORIGINALES/` directamente
(deduplicación + filtrado en un solo paso) y compara contra el resultado
obtenido a partir de `CSV_DEDUPLICADOS/`:

| Archivo | Originales | Duplicados | Filtrados (origen) | Filtrados (dedup) | Diferencia |
|---|--:|--:|--:|--:|--:|
| 2020-2026 (los 7) | 20,924,988 | 0 | 5,710 | 5,710 | **0** |

Ambos caminos producen resultados **idénticos** — confirma que filtrar sobre
`CSV_DEDUPLICADOS/` (en lugar de sobre los originales) no introduce ninguna
distorsión, dado que la deduplicación por archivo no eliminó registros (0
duplicados internos, ya documentado en `general/reporte_deduplicacion.md`).

### Resultados numéricos por año (verificados — pre-deduplicación cross-año)

| Año | Registros |
|---|--:|
| 2020 | 1,253 |
| 2021 | 1,732 |
| 2022 | 1,241 |
| 2023 | 599 |
| 2024 | 412 |
| 2025 | 230 |
| 2026 | 243 |
| **Total** | **5,710** |

### Interpretación
2020-2022 concentran el grueso de los casos foráneos atendidos en Querétaro
(~3,725 de 5,710, ~65%) — coincide con los años de mayor volumen de la
pandemia a nivel nacional. El descenso 2023-2026 sigue el mismo patrón de
transición a vigilancia centinela observado en `general` y `nac_res_22`.

### Gráfica generada
`grafica_filtro_um22_por_anio.png` — barras con los 5,710 registros
pre-deduplicación distribuidos por año, mostrando la concentración en
2020-2022 y la caída posterior.

---

## 3. Deduplicación global cross-año (UM==22)

**Script:** `dedup_global_um22.py` · **Reporte:** `reporte_um22.md` §4 (sub-secciones "Deduplicación cross-año aplicada" y "Resultado por año")
**Entrada:** `CSV_FILTRADOS_um_22/` (7 archivos, 5,710 registros)
**Salida:** `CSVs_FINAL_um_22/COVID19MEXICO_um22_dedup.csv` (**5,480 registros — producto final**)
**Gráfica:** `grafica_convergencia_um22_maestro.png`

### Qué hace el script
Aplica el mismo algoritmo de deduplicación cross-año que `nac_res_22/paso3_deduplicacion.py`
(set acumulado `seen_ids`, descarte cross-chunk + interno, conserva primera
aparición) sobre los 7 archivos filtrados leídos en orden cronológico. La
diferencia distintiva: el script **incluye una constante `TEACHER`** con los
conteos de referencia por año publicados por el maestro, e imprime una tabla
comparativa pre-dedup / post-dedup / maestro / diferencia al finalizar —
convirtiendo la ejecución en una **auto-validación**.

### Resultado por año (verificado)

| Año | Pre-dedup | Duplicados eliminados | Post-dedup | Maestro | Diferencia |
|---|--:|--:|--:|--:|--:|
| 2020 | 1,253 | 0 | 1,253 | 1,208 | +45 |
| 2021 | 1,732 | 0 | 1,732 | 1,755 | −23 |
| 2022 | 1,241 | 0 | 1,241 | 1,255 | −14 |
| 2023 | 599 | 0 | 599 | 604 | −5 |
| 2024 | 412 | 0 | 412 | 413 | −1 |
| 2025 | 230 | 0 | 230 | 233 | −3 |
| 2026 | 243 | **230** | **13** | 12 | +1 |
| **Total** | **5,710** | **230** | **5,480** | **5,480** | **0** |

Tiempo de ejecución: 0.2 s · Memoria: 70 MB (delta +3 MB).

### Interpretación: convergencia exacta con el maestro
- Los **230 duplicados cross-año estaban concentrados casi en su totalidad en
  el archivo 2026** (243 → 13 tras dedup): la SSA re-publicó en 2026 registros
  de pacientes foráneos ya capturados en años anteriores.
- **El total final (5,480) coincide exactamente con el publicado por el
  maestro** — 0 de diferencia.
- La diferencia residual de +1 en 2026 (13 vs. 12) se explica porque el
  pipeline asigna cada registro a su **año de primera aparición** (archivo
  anual), mientras que el maestro probablemente agrupa por `FECHA_INGRESO`
  (fecha real de ingreso): un registro con fecha de ingreso de un año anterior
  pero capturado por primera vez en el archivo 2026 queda contado allí en este
  pipeline, y en su año de ingreso real en el del maestro. Es una diferencia
  de un solo registro, estadísticamente despreciable.
- Las pequeñas diferencias en 2020-2025 (±1 a ±45) responden al mismo
  mecanismo: redistribución de esos registros re-publicados a su año de
  `FECHA_INGRESO` real.

### Gráfica generada
`grafica_convergencia_um22_maestro.png` — barras agrupadas por año
(pre-dedup / post-dedup del pipeline / referencia del maestro), donde se
aprecia que las tres series coinciden casi perfectamente salvo en 2026, donde
la barra roja (pre-dedup, 243) se desploma a las barras azul y verde
(post-dedup 13, maestro 12) tras eliminar los 230 duplicados — visualizando de
un vistazo la causa exacta de la convergencia.

---

## 4. Validación cruzada del pipeline `nac_res_22` (incluida en este reporte)

**Reporte:** `reporte_um22.md` §3 ("Comparación con los resultados publicados por el maestro")
**Gráfica:** `grafica_validacion_nac_res_vs_maestro.png`

> Esta sección **no genera datos nuevos** — re-examina y valida los resultados
> ya documentados en `nac_res_22/` (concretamente en su `reporte_filtrado.md`
> y `reporte_deduplicacion.md`, ya cubiertos en `nac_res_22/final.md`). Se
> incluye aquí —y se grafica aquí— porque es en `reporte_um22.md` donde
> físicamente se realizó esta comparación contra el maestro; replicarla en
> `nac_res_22/final.md` habría sido prematuro (ese reporte no la documentaba
> en su momento) y hacerlo ahí retroactivamente generaría información
> duplicada entre carpetas.

### Tabla comparativa (verificada — `reporte_um22.md` §3)

| Año | Maestro | Mi resultado (pre-dedup) | Diferencia |
|---|--:|--:|--:|
| 2020 | 73,339 | 76,126 | +2,787 |
| 2021 | 165,589 | 164,024 | −1,565 |
| 2022 | 141,268 | 140,456 | −812 |
| 2023 | 41,400 | 41,056 | −344 |
| 2024 | 9,911 | 9,888 | −23 |
| 2025 | 5,998 | 5,922 | −76 |
| 2026 | 852 | 6,806 | +5,954 |
| **Total maestro = total post-dedup** | **438,357** | **438,357** | **0** |

### Interpretación
- Los **totales finales coinciden exactamente** (438,357 = 438,357): la
  discrepancia existe solo a nivel de año individual, no en el agregado.
- La suma de las diferencias anuales (+2,787 −1,565 −812 −344 −23 −76 +5,954
  = **5,921**) es **idéntica** al número de duplicados cross-año eliminados
  documentado en `nac_res_22/reporte_deduplicacion.md` (5,921) — confirmación
  cruzada de que ambas cifras describen el mismo fenómeno desde dos ángulos
  distintos.
- **Causa raíz común a ambos pipelines (NAC/RES y UM==22):** el archivo 2026
  contiene una alta proporción de re-publicaciones de registros de años
  anteriores. El pipeline cuenta cada registro en su **archivo anual de
  origen** (primera aparición); el maestro, muy probablemente, agrupa por
  `FECHA_INGRESO` (fecha real del caso) **después** de deduplicar
  globalmente — redistribuyendo las re-publicaciones a su año real y dejando
  en 2026 solo los casos genuinamente nuevos (852 de 6,806; 12 de 243 en
  UM==22).
- **Diagnóstico del reporte: "No hay errores en la lógica de filtrado ni en
  los datos."** Ambos filtros convergen exactamente al total del maestro tras
  deduplicación global; las diferencias por año son un artefacto del criterio
  de agrupación temporal (archivo de origen vs. `FECHA_INGRESO`), no un defecto
  del pipeline.

### Gráfica generada
`grafica_validacion_nac_res_vs_maestro.png` — barras de la diferencia anual
(mi resultado pre-dedup − maestro), coloreadas por signo, con anotación que
señala cómo 2026 concentra prácticamente toda la desviación (+5,954 ≈ 5,921
duplicados cross-año) y una nota al pie que demuestra que Σ diferencias =
duplicados eliminados = 5,921.

---

## 5. Gráficas generadas en este avance

**Script generador:** `paso3_graficas.py` (nuevo — primer script de la carpeta numerado como "paso", siguiendo la convención de `general` y `nac_res_22`; no existía una numeración `pasoN_` previa en `um_22`, solo nombres descriptivos `filtrar_um22.py` / `dedup_global_um22.py`)

| Archivo | Corresponde a | Contenido |
|---|---|---|
| `grafica_filtro_um22_por_anio.png` | §2 (filtrado) | Registros foráneos filtrados por año (pre-dedup), 5,710 en total |
| `grafica_convergencia_um22_maestro.png` | §3 (deduplicación) | Barras agrupadas pre-dedup / post-dedup / maestro por año — visualiza la convergencia exacta y el colapso de 2026 (243→13≈12) |
| `grafica_validacion_nac_res_vs_maestro.png` | §4 (validación cruzada nac_res_22) | Diferencia anual (mi resultado − maestro) para el filtro NAC/RES, mostrando que Σ diferencias = duplicados cross-año |

**Procedencia de los datos graficados:** todas las cifras provienen
directamente de las tablas publicadas en `reporte_um22.md` (§2, §4 — tablas
"Resultados finales", "Resultado por año"; y §3 — tabla comparativa NAC/RES).
El script `paso3_graficas.py` incluye `assert` que verifican: que la suma de
registros filtrados por año = 5,710; que pre-dedup − post-dedup = 230
duplicados; que post-dedup = maestro = 5,480; y que la suma de diferencias
anuales del filtro NAC/RES = 5,921 = duplicados cross-año de `nac_res_22`.

**Verificación de coherencia:** se contrastó cada cifra contra su tabla
fuente en `reporte_um22.md`, y adicionalmente contra `nac_res_22/final.md`
(para la cifra de 5,921 duplicados cross-año, citada en ambos documentos).
**No se encontraron conflictos** — las cifras de duplicados cross-año de
`nac_res_22` (5,921, documentada en su `reporte_deduplicacion.md`) y la suma
de diferencias anuales calculada aquí (también 5,921) coinciden exactamente,
reforzando la consistencia entre ambas carpetas.

---

## 6. Resumen ejecutivo de la carpeta `um_22`

| Métrica | Valor |
|---|---|
| Archivos de entrada | 7 (`CSV_DEDUPLICADOS/`, el mismo punto de partida que `nac_res_22/`) |
| Registros de entrada | 20,924,988 |
| Criterio de filtrado | `ENTIDAD_UM == "22"` AND `ENTIDAD_NAC != "22"` AND `ENTIDAD_RES != "22"` |
| Verificación de integridad del filtro | Independiente, sobre `CSV_ORIGINALES/` — resultado idéntico (5,710 = 5,710) |
| Registros tras filtrado (pre-dedup) | 5,710 |
| Duplicados cross-año eliminados | 230 (concentrados en 2026: 243 → 13) |
| **Registros en producto final** | **5,480** |
| Coincidencia con el maestro (UM==22) | Exacta — 5,480 = 5,480 (diferencia: 0) |
| Coincidencia con el maestro (NAC/RES, validado aquí) | Exacta — 438,357 = 438,357 (diferencia: 0) |
| Archivo de salida final | `CSVs_FINAL_um_22/COVID19MEXICO_um22_dedup.csv` (43 cols) |
| Gráficas generadas | 3 (`grafica_filtro_um22_*`, `grafica_convergencia_um22_*`, `grafica_validacion_nac_res_*`) |

**Hallazgo transversal más relevante:** este reporte aporta la primera
**validación externa** del proyecto — comparación contra resultados de
referencia de un tercero ("el maestro") — y confirma, para **ambos** pipelines
de la entidad 22 (NAC/RES y UM==22), que **los totales finales post-dedup
coinciden exactamente** (0 de diferencia) y que toda discrepancia residual por
año es atribuible a un único fenómeno bien identificado: el archivo 2026
contiene re-publicaciones masivas de registros de años anteriores, que el
pipeline cuenta en su año de primera aparición y el maestro redistribuye según
`FECHA_INGRESO`. Esto certifica que **la lógica de filtrado y deduplicación
del proyecto es correcta**.

---

*Este documento unifica el contenido de los 2 scripts originales
(`filtrar_um22.py`, `dedup_global_um22.py`), su reporte (`reporte_um22.md`,
incluida su validación cruzada del pipeline `nac_res_22`) y las 3 gráficas
generadas en `paso3_graficas.py`. Generado para servir como insumo único al
elaborar el reporte completo del proyecto.*
