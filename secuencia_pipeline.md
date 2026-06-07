# Secuencia del Pipeline — COVID-19 México (2020–2026)

---

## Carpeta `general`

| # | Archivo | Script | Descripción |
|:-:|---------|--------|-------------|
| 1 | `reporte_analisis_encabezados.md` | `paso1_analisis_encabezados.py` | Auditoría de columnas y detección de esquemas incompatibles entre años |
| 2 | `reporte_normalizar_archivos.md` | `paso2_normalizar_archivos.py` | Unificación a esquema canónico de **43 columnas** (RESULTADO_LAB y RESULTADO_PCR conservadas por separado) |
| 3 | `reporte_limpieza.md` | `paso3_limpieza.py` | Reemplazo del centinela `9999-99-99` en `FECHA_DEF` → `"NA"` |
| 4 | `reporte_deduplicacion.md` | `paso4_deduplicacion.py` | Deduplicación por `ID_REGISTRO` dentro de cada archivo anual |
| 5 | `reporte_auditoria_catalogos.md` | `paso5_auditoria_catalogos.py` | Auditoría de catálogos SSA vs. valores en `CSV_DEDUPLICADOS`; detección del esquema (42 legacy vs. 43 corregido) |

**Entrada:** `CSV_ORIGINALES/` (7 archivos, 20,924,988 registros)
**Salida:** `CSV_DEDUPLICADOS/` (7 archivos, **43 columnas**, esquema canónico)

---

## Carpeta `nac_res_22`

| # | Archivo | Script | Descripción |
|:-:|---------|--------|-------------|
| 1 | `reporte_filtrado.md` | `paso1_filtrado.py` | Filtrado por `ENTIDAD_NAC == 22` OR `ENTIDAD_RES == 22` sobre los 7 archivos deduplicados |
| 2 | `reporte_concatenacion.md` | `paso2_concatenacion.py` | Unión cronológica de los 7 archivos filtrados en un solo CSV |
| 3 | `reporte_deduplicacion.md` | `paso3_deduplicacion.py` | Deduplicación global cross-año por `ID_REGISTRO` |

**Entrada:** `CSV_DEDUPLICADOS/` (salida del paso 4 general)
**Salida:** `CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_dedup.csv` (438,357 registros únicos)

---

## Carpeta `um_22`

| # | Archivo | Scripts | Descripción |
|:-:|---------|---------|-------------|
| 1 | `reporte_um22.md` | `filtrar_um22.py` + `dedup_global_um22.py` | Filtrado de pacientes foráneos atendidos en UM de Querétaro (`ENTIDAD_UM == 22` AND `ENTIDAD_NAC != 22` AND `ENTIDAD_RES != 22`), seguido de deduplicación global cross-año |

**Entrada:** `CSV_DEDUPLICADOS/` (salida del paso 4 general)
**Salida:** `CSVs_FINAL_um_22/COVID19MEXICO_um22_dedup.csv` (5,480 registros únicos)

---

## Carpeta `nac_res_um_suma`

| # | Archivo | Script | Descripción |
|:-:|---------|--------|-------------|
| 1 | `reporte_suma.md` | `suma_por_anio.py` | Suma de ambos pipelines (NAC/RES + UM==22) para obtener el total de casos vinculados a la entidad 22 por año |

**Entrada:** `CSVs_FINAL_nac_res_22/` + `CSVs_FINAL_um_22/`
**Salida:** Tabla comparativa por año (443,837 registros únicos totales)

---

## Carpeta `FINAL_CSV`

| # | Archivo | Script | Descripción |
|:-:|---------|--------|-------------|
| 1 | `reporte_concatenacion_final.md` | `paso1_concatenacion.py` | Unión de los dos pipelines deduplicados en un único CSV definitivo |
| 2 | `reporte_concatenacion_final.md` | `paso2_analisis_duplicados.py` | Verificación de integridad: confirma 0 duplicados por diseño |

**Entrada:** `CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_dedup.csv` + `CSVs_FINAL_um_22/COVID19MEXICO_um22_dedup.csv`
**Salida:** `FINAL_CSV/COVID19MEXICO_entidad22_final.csv` (443,837 registros · 43 columnas)

---

## Carpeta `sequence`

| # | Archivo de salida | Script | Descripción |
|:-:|-------------------|--------|-------------|
| 0 | `00_base.csv` | `replacements.py` | Copia literal del CSV final (443,837 filas · 43 columnas); punto de partida de la cadena |
| 1 | `01_ORIGEN.csv` | `replacements.py` | Catálogo `ORIGEN` |
| 2 | `02_SECTOR.csv` | `replacements.py` | Catálogo `SECTOR` |
| 3 | `03_SEXO.csv` | `replacements.py` | Catálogo `SEXO` |
| 4 | `04_TIPO_PACIENTE.csv` | `replacements.py` | Catálogo `TIPO_PACIENTE` |
| 5 | `05_SI_NO.csv` | `replacements.py` | 20 columnas SI/NO: `INTUBADO`, `NEUMONIA`, `EMBARAZO`, … |
| 6 | `06_NACIONALIDAD.csv` | `replacements.py` | Catálogo `NACIONALIDAD` |
| 7 | `07_RESULTADO_LAB.csv` | `replacements.py` | Catálogo `RESULTADO_LAB` ⚠️ `NA` y `""` sin mapeo (esperado) |
| 8 | `08_RESULTADO_PCR.csv` | `replacements.py` | Catálogo `RESULTADO_PCR` ⚠️ `NA` y `""` sin mapeo (esperado) |
| 9 | `09_RESULTADO_ANTIGENO.csv` | `replacements.py` | Catálogo `RESULTADO_ANTIGENO` |
| 10 | `10_CLASIFICACION_FINAL_COVID.csv` | `replacements.py` | Catálogo `CLASIFICACION_FINAL_COVID` |
| 11 | `11_CLASIFICACION_FINAL_FLU.csv` | `replacements.py` | Catálogo `CLASIFICACION_FINAL_FLU` ⚠️ `NA` y `""` sin mapeo (esperado) |
| 12 | `12_ENTIDADES.csv` | `replacements.py` | 3 columnas de entidad: `ENTIDAD_UM`, `ENTIDAD_NAC`, `ENTIDAD_RES` |
| 13 | `13_MUNICIPIO_RES.csv` | `replacements.py` | `MUNICIPIO_RES` condicionado a `ENTIDAD_RES == "QUERÉTARO"` (417,269 filas) |
| 14 | `14_MUNICIPIO_RES_COMPLETO.csv` | `replacements.py` | `MUNICIPIO_RES` global para el resto de entidades usando búsqueda compuesta (26,568 filas) |

**Entrada:** `FINAL_CSV/COVID19MEXICO_entidad22_final.csv` (443,837 filas · 43 columnas)
**Salida:** `sequence/14_MUNICIPIO_RES_COMPLETO.csv` (443,837 filas · 43 columnas · todos los campos de catálogo sustituidos)

**Mecanismo:** el script `replacements.py` aplica reemplazos de forma **secuencial e incremental**: cada paso lee el CSV del paso anterior, transforma la(s) columna(s) indicada(s) y escribe un archivo nuevo. Los pasos completados quedan registrados en `checkpoints.json` y se omiten automáticamente en ejecuciones posteriores. El reporte detallado se genera automáticamente en `sequence/reporte.md`.

---

## Carpeta `producto1`

**Posición:** séptimo y último eslabón del pipeline. Toma el producto final
legible de `sequence/` (`14_MUNICIPIO_RES_COMPLETO.csv`, 443,837 filas · 43
columnas) y lo transforma en el **producto analítico final del proyecto**:
recorta columnas no analíticas, deriva 3 columnas de duración (en días) entre
eventos clínicos, y calcula la tasa de mortalidad 2020 cruzando con datos
externos de población (INEGI).

| # | Cambio | Archivo de salida | Descripción |
|:-:|--------|-------------------|-------------|
| 1 | Eliminación de columnas | `14_MUNICIPIO_RES_COMPLETO.csv` (sobrescrito) | Elimina `FECHA_ACTUALIZACION` e `ID_REGISTRO` (43 → 41 columnas; 443,837 filas sin cambio) |
| 2 | Columnas derivadas de fechas | `14_MUNICIPIO_RES_COMPLETO_DIAS.csv` | Agrega `Días sin atención` (`FECHA_INGRESO − FECHA_SINTOMAS`), `Días contagio` (`FECHA_DEF − FECHA_SINTOMAS`) y `Días atención` (`FECHA_DEF − FECHA_INGRESO`) — 41 → 44 columnas |
| 3 | Totales de defunciones por año | *(análisis, sin archivo nuevo)* | Cuenta defunciones válidas (`FECHA_DEF` con fecha real) por año 2020-2026: 9,732 totales |
| 4 | Tasa de mortalidad 2020 | *(análisis, sin archivo nuevo)* | `calcular_tasa_mortalidad.py` — tasa bruta (general/hombres/mujeres) cruzando defunciones de residentes de Querétaro contra población INEGI 2020 |

**Entrada:** `sequence/14_MUNICIPIO_RES_COMPLETO.csv` (443,837 filas · 43 columnas)
**Salida final:** `producto1/14_MUNICIPIO_RES_COMPLETO_DIAS.csv` (443,837 filas · 44 columnas — **producto analítico final del proyecto**)

**Mecanismo:** a diferencia de `sequence/` (que opera con un script y
checkpoints), `producto1/` documenta sus transformaciones de forma manual e
incremental directamente en `reporte.md` (4 "Cambios" fechados y explicados
uno por uno), con un único script propio (`calcular_tasa_mortalidad.py`) para
el cálculo final. El criterio de filtrado por `ENTIDAD_RES` (no `ENTIDAD_UM`)
para que numerador y denominador de la tasa se refieran a la misma población
está explícitamente razonado en el reporte y en el docstring del script.

---

## Archivos finales verificados

| Archivo | Ubicación | Filas | Columnas | Fecha | Estado |
|---------|-----------|------:|:--------:|-------|--------|
| `COVID19MEXICO_nac_res_22_dedup.csv` | `CSVs_FINAL_nac_res_22/` | 438,357 | 43 | 2026-06-04 | ✅ Re-ejecutado (43 cols canónicas) |
| `COVID19MEXICO_um22_dedup.csv` | `CSVs_FINAL_um_22/` | 5,480 | 43 | 2026-06-04 | ✅ Re-ejecutado (43 cols canónicas) |
| *(suma total — sin archivo propio)* | `nac_res_um_suma/` | **443,837** | — | 2026-06-04 | ✅ Verificado — coincide con maestro (dif: 0) |
| `COVID19MEXICO_entidad22_final.csv` | `FINAL_CSV/` | 443,837 | 43 | 2026-06-04 | ✅ Re-ejecutado — 0 duplicados, integridad OK |
| `14_MUNICIPIO_RES_COMPLETO.csv` | `sequence/` | 443,837 | 43 | 2026-06-06 | ✅ Todos los campos de catálogo sustituidos — 0 códigos numéricos en `MUNICIPIO_RES` |
| `14_MUNICIPIO_RES_COMPLETO.csv` | `producto1/` | 443,837 | 41 | 2026-06-06 | ✅ Copia recortada (sin `FECHA_ACTUALIZACION` ni `ID_REGISTRO`) |
| `14_MUNICIPIO_RES_COMPLETO_DIAS.csv` | `producto1/` | 443,837 | 44 | 2026-06-06 | ✅ **Producto analítico final** — 41 cols + 3 derivadas de fechas |

> El pipeline completo fue re-ejecutado el 2026-06-04. `CSV_DEDUPLICADOS/` tiene **43 columnas**
> verificadas; `nac_res_22/` y `um_22/` regeneraron sus salidas finales con el mismo esquema;
> `nac_res_um_suma/` confirmó el total de **443,837 registros únicos**; `FINAL_CSV/` produjo
> el CSV definitivo con integridad verificada (0 duplicados). La cadena de reemplazos
> de catálogo (`sequence/`) finalizó el 2026-06-06 con `14_MUNICIPIO_RES_COMPLETO.csv`,
> eliminando los últimos códigos numéricos en `MUNICIPIO_RES`. Finalmente, `producto1/`
> tomó ese archivo, lo recortó a 41 columnas, derivó 3 columnas de duración en días y
> calculó la tasa de mortalidad 2020 — cerrando el pipeline con
> `14_MUNICIPIO_RES_COMPLETO_DIAS.csv` (443,837 filas · 44 columnas) como **producto
> analítico final del proyecto**.

### Cadena de entradas/salidas confirmada por los scripts

| Script | Lee de | Escribe en |
|--------|--------|-----------|
| `general/paso1_analisis_encabezados.py` | `CSV_ORIGINALES/` | `general/reporte_encabezados.csv` |
| `general/paso2_normalizar_archivos.py` | `CSV_ORIGINALES/` | `CSV_NORMALIZADOS/` (43 cols) |
| `general/paso3_limpieza.py` | `CSV_NORMALIZADOS/` | `CSV_LIMPIOS/` |
| `general/paso4_deduplicacion.py` | `CSV_LIMPIOS/` | `CSV_DEDUPLICADOS/` (43 cols) |
| `general/paso5_auditoria_catalogos.py` | `CSV_DEDUPLICADOS/` | `general/reporte_auditoria_catalogos.md` |
| `nac_res_22/paso1_filtrado.py` | `CSV_DEDUPLICADOS/` | `CSV_FILTRADOS_nac_res_22/` |
| `nac_res_22/paso2_concatenacion.py` | `CSV_FILTRADOS_nac_res_22/` | `CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_concat.csv` |
| `nac_res_22/paso3_deduplicacion.py` | `...nac_res_22_concat.csv` | `CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_dedup.csv` |
| `um_22/filtrar_um22.py` | `CSV_DEDUPLICADOS/` | `CSV_FILTRADOS_um_22/` |
| `um_22/dedup_global_um22.py` | `CSV_FILTRADOS_um_22/` | `CSVs_FINAL_um_22/COVID19MEXICO_um22_dedup.csv` |
| `nac_res_um_suma/suma_por_anio.py` | `CSV_FILTRADOS_nac_res_22/` + `CSV_FILTRADOS_um_22/` + archivos dedup finales | Tabla comparativa (consola) — 443,837 únicos |
| `FINAL_CSV/paso1_concatenacion.py` | `CSVs_FINAL_nac_res_22/...dedup.csv` + `CSVs_FINAL_um_22/...dedup.csv` | `FINAL_CSV/COVID19MEXICO_entidad22_final.csv` (43 cols) |
| `FINAL_CSV/paso2_analisis_duplicados.py` | `FINAL_CSV/COVID19MEXICO_entidad22_final.csv` | Consola — verificación de integridad (0 duplicados) |
| `sequence/replacements.py` (pasos 1–14) | `FINAL_CSV/COVID19MEXICO_entidad22_final.csv` → cadena encadenada | `sequence/14_MUNICIPIO_RES_COMPLETO.csv` (todos los catálogos sustituidos) |
| `producto1/` — Cambios 1-2 (manuales, documentados en `reporte.md`) | `sequence/14_MUNICIPIO_RES_COMPLETO.csv` | `producto1/14_MUNICIPIO_RES_COMPLETO.csv` (41 cols) → `producto1/14_MUNICIPIO_RES_COMPLETO_DIAS.csv` (44 cols) |
| `producto1/calcular_tasa_mortalidad.py` — Cambio 4 | `producto1/14_MUNICIPIO_RES_COMPLETO_DIAS.csv` | Consola — tasa de mortalidad 2020 (general/hombres/mujeres) |

### Observaciones

- **Esquema canónico:** desde 2026-06-04 el esquema es de **43 columnas**. `CSV_NORMALIZADOS/`, `CSV_LIMPIOS/`, `CSV_DEDUPLICADOS/`, `CSV_FILTRADOS_nac_res_22/`, `CSV_FILTRADOS_um_22/` y los archivos finales de ambos pipelines fueron regenerados el mismo día.
- `CSVs_FINAL_nac_res_22/COVID19MEXICO_FINAL.csv` — artefacto de una iteración anterior (2026-05-27). Mismas 438,357 filas y 42 columnas que el dedup; no lo referencia ningún script ni `.md`. Puede eliminarse.
- `CSVs_FINAL_um_22/.~lock.COVID19MEXICO_um22_dedup.csv#` — archivo de bloqueo de LibreOffice, no es un CSV real.
- `um_22/filtrar_um22.py` usa rutas absolutas hardcodeadas en lugar de `os.path.dirname(__file__)` como el resto de scripts.
- `general/paso3_limpieza.py` muestra `"PASO 1"` en el banner de consola; error cosmético, no afecta la ejecución.

---

## Flujo completo

```
CSV_ORIGINALES/  (7 archivos · 20,924,988 registros)
        │
        ▼ general/paso1  —  análisis de encabezados
        ▼ general/paso2  —  normalización a 43 columnas
        ▼ general/paso3  —  limpieza FECHA_DEF
        ▼ general/paso4  —  deduplicación por año
        │
CSV_DEDUPLICADOS/  (7 archivos · 43 columnas)
        │
        ▼ general/paso5  —  auditoría de catálogos SSA
        │
        ├──────────────────────────────────────────────┐
        ▼ nac_res_22/paso1  —  filtrado NAC/RES == 22  │  ▼ um_22/filtrar_um22.py  —  filtrado UM==22
        ▼ nac_res_22/paso2  —  concatenación           │  ▼ um_22/dedup_global_um22.py
        ▼ nac_res_22/paso3  —  dedup cross-año         │
        │                                              │
        │  438,357 registros                           │  5,480 registros
        └──────────────────┬───────────────────────────┘
                           ▼ nac_res_um_suma/suma_por_anio.py
                     443,837 registros únicos
                           │
                           ▼ FINAL_CSV/paso1_concatenacion.py
                           ▼ FINAL_CSV/paso2_analisis_duplicados.py
                           │
              FINAL_CSV/COVID19MEXICO_entidad22_final.csv
                     (443,837 filas · 43 columnas · 0 duplicados)
                           │
                           ▼ sequence/replacements.py  —  pasos 1–14
                           │  (catálogo secuencial · checkpoints · reporte automático)
                           │
              sequence/14_MUNICIPIO_RES_COMPLETO.csv
                     (443,837 filas · 43 columnas · 0 códigos numéricos restantes)
                           │
                           ▼ producto1/  —  Cambios 1-4 (recorte + columnas derivadas + análisis)
                           │  (manual e incremental · documentado en reporte.md)
                           │
              producto1/14_MUNICIPIO_RES_COMPLETO_DIAS.csv
                     (443,837 filas · 44 columnas · PRODUCTO ANALÍTICO FINAL DEL PROYECTO)
```

---

## Conclusiones — Por qué se trabajó así

### 1. Separación entre filtrado y reemplazo de catálogos

El pipeline de filtrado (`general/`, `nac_res_22/`, `um_22/`, `FINAL_CSV/`) opera sobre los datos crudos con códigos numéricos SSA. Mantenerlos numéricos durante el filtrado y la deduplicación garantiza que las comparaciones (`ENTIDAD_NAC == "22"`) sean exactas y reproducibles, sin depender de cómo se hayan escrito los nombres en texto. Los reemplazos de catálogo se realizan únicamente al final, sobre el CSV definitivo ya limpio y deduplicado, evitando que un error tipográfico en un nombre de catálogo invalide algún filtro.

### 2. Reemplazo de MUNICIPIO_RES en dos pasos (13 + 14)

El catálogo SSA de municipios es un catálogo **anidado**: el mismo código `001` representa un municipio distinto según la entidad federativa (e.g., `001` es "AGUASCALIENTES" en entidad 01, pero "ENSENADA" en entidad 02). Esto impide un mapeo directo por código.

El pipeline incluye 443,837 registros, de los cuales:

- **417,269 (94.0 %)** tienen `ENTIDAD_RES == "QUERÉTARO"` (entidad 22). Para estos registros el contexto de la entidad es fijo y conocido, por lo que el paso 13 aplica directamente el subcatálogo de los 18 municipios queretanos sin necesidad de cruzar con otra columna. Esto es una optimización: se resuelve la gran mayoría de los registros con una lógica simple y verificable de forma independiente.

- **26,568 (6.0 %)** tienen `ENTIDAD_RES` distinta de Querétaro. Son pacientes nacidos en Querétaro pero residentes en otro estado, o pacientes foráneos atendidos en unidades médicas queretanas (pipeline `um_22`). Para estos registros el municipio de residencia pertenece a una de las otras 31 entidades del país, y el código de 3 dígitos solo tiene sentido junto con la clave de entidad. El paso 14 aplica una **búsqueda compuesta** (`ENTIDAD_RES` + `MUNICIPIO_RES`) contra la hoja completa del catálogo SSA, cubriendo los 2,501 municipios del país.

Esta separación en dos pasos también facilita la auditoría: el paso 13 es verificable contra los 18 municipios de Querétaro (catálogo pequeño y bien conocido), mientras que el paso 14 cubre el universo nacional con cobertura total confirmada (26,568 / 26,568 registros mapeados, 0 inesperados).

### 3. Incrementalidad y trazabilidad del pipeline `sequence/`

El script `replacements.py` escribe un archivo CSV por cada paso y registra el estado en `checkpoints.json`. Esto permite:
- Re-ejecutar un único paso sin rehacer todo desde cero.
- Auditar cualquier transformación intermedia comparando el archivo de entrada y el de salida del paso correspondiente.
- Agregar nuevos pasos de reemplazo sin riesgo de afectar los pasos ya validados.

El `reporte.md` se regenera automáticamente al completar cada paso, documentando conteos exactos, valores inesperados y fechas de ejecución.
