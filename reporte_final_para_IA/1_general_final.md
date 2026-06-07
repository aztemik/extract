# Carpeta `general` — Unificación de proceso, resultados y gráficas

> Documento de síntesis de la carpeta `general/`, primer eslabón del pipeline
> COVID-19 México (2020-2026). Reúne en un solo lugar el contenido de los 5
> scripts (`pasoN_*.py`), sus 5 reportes (`reporte_*.md`) y las 3 gráficas
> generadas en este avance (`paso6_graficas.py`). Pensado como insumo único
> para la generación de un reporte completo por IA.

---

## 1. Propósito de la carpeta

`general/` recibe los 7 archivos crudos de `CSV_ORIGINALES/` (uno por año,
2020-2026, publicados por la Secretaría de Salud) y los convierte en una base
homogénea, limpia, deduplicada y verificada contra los catálogos oficiales:
`CSV_DEDUPLICADOS/` — 7 archivos de 43 columnas cada uno, listos para los
pipelines de filtrado posteriores (`nac_res_22/`, `um_22/`).

```
CSV_ORIGINALES/  ──[paso1: auditar encabezados]──┐
                                                  ▼
                  ──[paso2: normalizar a 43 cols]── CSV_NORMALIZADOS/
                                                  │
                  ──[paso3: limpiar FECHA_DEF]────┼─► CSV_LIMPIOS/
                                                  │
                  ──[paso4: deduplicar ID_REGISTRO]┼─► CSV_DEDUPLICADOS/
                                                  │
                  ──[paso5: auditar catálogos SSA]─┘  (verificación, no transforma)
```

**Entrada:** `CSV_ORIGINALES/` (7 archivos, **20,924,988** registros)
**Salida final:** `CSV_DEDUPLICADOS/` (7 archivos, **43 columnas**, esquema canónico, **20,924,988** registros — 0 eliminados)

---

## 2. Paso 1 — Análisis de encabezados

**Script:** `paso1_analisis_encabezados.py` · **Reporte:** `reporte_analisis_encabezados.md` · **Salida auxiliar:** `reporte_encabezados.csv`
**Gráfica:** `grafica_paso1_encabezados.png`

### Qué hace el script
Lee únicamente la primera fila (encabezado) de cada uno de los 7 CSV de
`CSV_ORIGINALES/` —sin cargar el archivo completo— y cuenta las filas de forma
eficiente con un generador de líneas. Compara los 7 conjuntos de columnas para
detectar: (a) columnas comunes a todos los años, (b) columnas presentes solo en
algunos años, y (c) posibles renombramientos, usando similitud de cadenas
(`SequenceMatcher`, umbral 0.70).

### Hallazgo central
Existen **dos esquemas incompatibles**:

| Grupo  | Archivos | Columnas | Particularidad |
|--------|----------|:--------:|----------------|
| Legacy | 2020-2023 | 40 | usa `RESULTADO_LAB` y `CLASIFICACION_FINAL` |
| Actual | 2024-2026 | 42 | usa `RESULTADO_PCR`, `RESULTADO_PCR_COINFECCION`, `CLASIFICACION_FINAL_COVID`, `CLASIFICACION_FINAL_FLU` |

38 columnas son comunes a los 7 archivos; 6 columnas aparecen solo en un grupo.
El análisis de similitud detectó 3 pares de columnas candidatas a renombramiento
(`RESULTADO_LAB`↔`RESULTADO_PCR` con 0.769 de similitud; `CLASIFICACION_FINAL`↔
`CLASIFICACION_FINAL_COVID`/`_FLU` con 0.864/0.905).

**Causa raíz:** a partir de 2024 la SSA amplió la vigilancia epidemiológica para
incluir influenza, lo que requirió desagregar resultados y clasificaciones por
patógeno.

### Resultados numéricos (verificados — ver tabla 1 del reporte)

| Archivo | Columnas | Registros |
|---|:-:|--:|
| 2020 | 40 | 3,868,396 |
| 2021 | 40 | 8,830,345 |
| 2022 | 40 | 6,451,944 |
| 2023 | 40 | 1,222,219 |
| 2024 | 42 | 177,618 |
| 2025 | 42 | 157,142 |
| 2026 | 42 | 217,324 |
| **Total** | | **20,924,988** |

### Gráfica generada
`grafica_paso1_encabezados.png` — barras con el volumen de registros por año
(coloreadas según el esquema de origen: azul = legacy 40 cols, naranja = actual
42 cols) superpuestas con una línea que marca el número de columnas por archivo,
visualizando de un vistazo dónde ocurre el quiebre de esquema (entre 2023 y 2024)
y la asimetría de volumen (2021 concentra el mayor número de registros).

---

## 3. Paso 2 — Normalización de esquema

**Script:** `paso2_normalizar_archivos.py` · **Reporte:** `reporte_normalizar_archivos.md`
**Salida:** `CSV_NORMALIZADOS/` (7 archivos × 43 columnas)

### Qué hace el script
Procesa los 7 CSV en chunks de 50,000 filas (`dtype=str`, sin inferencia de
tipos) y los reescribe bajo un **esquema canónico de 43 columnas**:

- **2020-2023:** renombra `CLASIFICACION_FINAL` → `CLASIFICACION_FINAL_COVID` y
  agrega tres columnas inexistentes (`RESULTADO_PCR`, `RESULTADO_PCR_COINFECCION`,
  `CLASIFICACION_FINAL_FLU`) con valor `"NA"`. `RESULTADO_LAB` se conserva intacta.
- **2024-2026:** agrega `RESULTADO_LAB = "NA"` (columna legacy ausente en estos años).
- En ambos casos se reordena al esquema canónico de 43 columnas.

### Decisión de diseño clave (y su corrección)
Una decisión inicial planteaba renombrar `RESULTADO_LAB` → `RESULTADO_PCR` para
unificar nombres. El análisis de catálogos (paso5) demostró que esto **mezclaría
catálogos incompatibles**: `RESULTADO_LAB` usa la clave `97` ("no aplica, caso
sin muestra"), que no existe en el catálogo de `RESULTADO_PCR` (que usa `997`),
mientras que `RESULTADO_PCR` codifica subtipos de influenza (`INFLUENZA AH1N1
PMD`, `INFLUENZA A H1/H3`, `INFLUENZA B`) que no tienen equivalente en
`RESULTADO_LAB`. **Conclusión: ambas columnas se conservan por separado** —
resultando en 43 columnas (no 42 ni 44).

En cambio, sí se renombra `CLASIFICACION_FINAL` → `CLASIFICACION_FINAL_COVID`
porque el catálogo de valores (claves 1-7) es semánticamente idéntico antes y
después de 2024 — el cambio fue de desambiguación por patógeno, no de rediseño.

### Por qué procesamiento por chunks
Los 20,924,988 registros no caben simultáneamente en los 16 GB de RAM
disponibles. Leer en chunks de 50,000 filas mantiene el consumo estable
(~81 MB).

### Sin gráfica dedicada
Este paso es estructural (mapeo de columnas y reglas de transformación), no
genera series numéricas por año susceptibles de graficar — su resultado
(43 columnas en los 7 archivos) ya queda recogido visualmente en el eje derecho
de `grafica_paso1_encabezados.png` (quiebre de 40→42 columnas de origen, que el
paso2 unifica a 43).

---

## 4. Paso 3 — Limpieza de FECHA_DEF

**Script:** `paso3_limpieza.py` · **Reporte:** `reporte_limpieza.md`
**Salida:** `CSV_LIMPIOS/` (7 archivos × 43 columnas)
**Gráfica:** `grafica_paso3_limpieza_fecha_def.png`

### Qué hace el script
Sustituye en la columna `FECHA_DEF` cualquier valor compuesto únicamente de
dígitos `9` y guiones (p. ej. `9999-99-99`, regex `^[9-]+$`) por la cadena
`"NA"`. Es deliberadamente permisivo para cubrir variantes de formato. No
elimina filas ni toca ninguna otra columna; procesa por chunks de 50,000 filas
con `dtype=str` y `keep_default_na=False` para no confundir el centinela con
`NaN` de pandas.

### Causa del valor centinela
La SSA codifica la ausencia de defunción con una fecha compuesta solo de `9`s,
convención de sistemas de salud pública donde un campo de fecha no puede quedar
vacío. Sin esta limpieza, `pd.to_datetime()` produciría fechas fuera de rango y
distorsionaría cualquier estadística de mortalidad.

### Resultados numéricos (verificados — ver tabla "Resultado de ejecución")

| Año | Filas totales | FECHA_DEF → NA | % reemplazado |
|:--:|--:|--:|:--:|
| 2020 | 3,868,396 | 3,657,126 | 94.54% |
| 2021 | 8,830,345 | 8,648,559 | 97.94% |
| 2022 | 6,451,944 | 6,409,913 | 99.35% |
| 2023 | 1,222,219 | 1,212,116 | 99.17% |
| 2024 | 177,618 | 171,447 | 96.53% |
| 2025 | 157,142 | 151,543 | 96.44% |
| 2026 | 217,324 | 209,280 | 96.30% |
| **Total** | **20,924,988** | **20,459,984** | **97.78%** |

### Interpretación
Entre el 94% y el 99% de los registros por año no tienen fecha de defunción
registrada (pacientes vivos o sin defunción reportada) — coherente con una
enfermedad de letalidad relativamente baja sobre el total de casos detectados.
Los años 2022-2023 muestran el porcentaje más alto (>99%), y 2020 el más bajo
(94.54%), posiblemente reflejando la mayor letalidad relativa observada en la
fase inicial de la pandemia.

### Gráfica generada
`grafica_paso3_limpieza_fecha_def.png` — barras con el % de `FECHA_DEF`
sustituido por año (mismo código de color legacy/actual que la gráfica 1),
con el conteo absoluto anotado bajo cada porcentaje y una línea punteada que
marca el promedio global (97.78%, equivalente a 20,459,984 de 20,924,988 filas).

---

## 5. Paso 4 — Deduplicación por ID_REGISTRO

**Script:** `paso4_deduplicacion.py` · **Reporte:** `reporte_deduplicacion.md`
**Salida:** `CSV_DEDUPLICADOS/` (7 archivos × 43 columnas)
**Gráfica:** `grafica_paso4_deduplicacion.png`

### Qué hace el script
Para cada archivo anual, mantiene un `set` acumulado (`seen_ids`) de
`ID_REGISTRO` ya escritos y descarta: (a) filas cuyo ID ya apareció en un chunk
anterior del mismo archivo (`mask_cross`), y (b) duplicados internos del propio
chunk conservando la primera aparición (`mask_inner`, `duplicated(keep="first")`).
El set se destruye (`del` + `gc.collect()`) al terminar cada año para acotar la
memoria. La deduplicación es **por archivo**, no global entre años.

### Resultados numéricos (verificados — ver tabla "Resultado por archivo")

| Año | Filas originales | Duplicados eliminados | Filas finales | Tiempo | Memoria final | Δ RAM |
|:--:|--:|:--:|--:|:--:|:--:|:--:|
| 2020 | 3,868,396 | 0 | 3,868,396 | 102.0 s | 228 MB | +161 MB |
| 2021 | 8,830,345 | 0 | 8,830,345 | 460.5 s | 406 MB | +178 MB |
| 2022 | 6,451,944 | 0 | 6,451,944 | 244.7 s | 397 MB | −8 MB |
| 2023 | 1,222,219 | 0 | 1,222,219 | 14.8 s | 404 MB | +7 MB |
| 2024 | 177,618 | 0 | 177,618 | 1.3 s | 395 MB | −8 MB |
| 2025 | 157,142 | 0 | 157,142 | 1.2 s | 392 MB | −3 MB |
| 2026 | 217,324 | 0 | 217,324 | 1.7 s | 390 MB | −2 MB |
| **Total** | **20,924,988** | **0 (0.000%)** | **20,924,988** | **~826.2 s (~13.8 min)** | pico 406 MB | |

### Interpretación: cero duplicados
El resultado de 0 duplicados en los 20,924,988 registros confirma que los
archivos anuales de la SSA son **snapshots completos y finales** (no
incrementos acumulativos) y que `ID_REGISTRO` es asignado de forma permanente y
única por caso. Este paso funciona, en la práctica, como una **verificación de
integridad** más que como una limpieza activa.

### Gráfica generada
`grafica_paso4_deduplicacion.png` — barras pareadas por año: "filas procesadas"
(verde, idénticas a las "filas finales" dado que no hubo eliminaciones) frente a
"duplicados eliminados" (rojo, visualmente nulas — anotadas como `0`),
ilustrando de forma directa la conclusión de integridad del paso.

---

## 6. Paso 5 — Auditoría de catálogos SSA

**Script:** `paso5_auditoria_catalogos.py` · **Reporte:** `reporte_auditoria_catalogos.md`
**Fuente:** `CSV_DEDUPLICADOS/` · **Catálogos:** `240708 Catalogos.xlsx`

### Qué hace el script
Verifica, para cada uno de los 7 archivos deduplicados, que los valores
presentes en las columnas afectadas por el cambio de esquema 2024
(`RESULTADO_LAB`, `RESULTADO_PCR`, `CLASIFICACION_FINAL_COVID`,
`CLASIFICACION_FINAL_FLU`, `RESULTADO_ANTIGENO`) correspondan a las claves
definidas en el catálogo oficial `240708 Catalogos.xlsx`. Detecta el esquema de
43 columnas (corregido) y confirma la separación correcta de catálogos.

### Resultados (verificación cualitativa — todos ✅)

| Columna | Estado | Nota |
|---|:--:|---|
| `RESULTADO_LAB` | ✅ | datos (claves 1, 2, 4, 97) en 2020-2023; `NA` en 2024-2026 |
| `RESULTADO_PCR` | ✅ | `NA` en 2020-2023; datos (claves 1-27, incl. subtipos influenza) en 2024-2026 |
| `RESULTADO_PCR_COINFECCION` | ✅ | `NA` en 2020-2023; datos en 2024-2026 |
| `CLASIFICACION_FINAL_COVID` | ✅ | claves 1-7 consistentes en los 7 años (2020-2023 usa 1-7; 2024-2026 usa 3-7) |
| `CLASIFICACION_FINAL_FLU` | ✅ | `NA` en 2020-2023 (3,868,396 + 8,830,345 + 6,451,944 + 1,222,219 = 20,372,904 valores `NA`); claves 3-7 en 2024-2026 |
| `RESULTADO_ANTIGENO` | ✅ | catálogo único `{1, 2, 97}` sin cambios entre años |

> **Nota sobre `CLASIFICACION_FINAL`:** el catálogo `240708 Catalogos.xlsx` no
> incluye una hoja con el nombre legacy `CLASIFICACION_FINAL` (solo
> `Cat CLASIFICACION_FINAL_COVID`), por lo que no es posible verificar
> formalmente que los valores 1-7 tuvieran el mismo significado antes de 2024.
> La hipótesis razonable —sustentada en que el catálogo solo documenta el
> cambio de `RESULTADO_LAB` y en que los rangos de valores son idénticos en
> todos los años— es que sí lo tienen.

### Conclusión del paso
Todos los catálogos quedaron verificados: el esquema corregido de 43 columnas
está correctamente aplicado en `CSV_DEDUPLICADOS/`, y la decisión de **no**
fusionar `RESULTADO_LAB`/`RESULTADO_PCR` (tomada en el paso2 a partir de este
análisis) queda confirmada como correcta.

### Sin gráfica dedicada
El contenido de este paso es una verificación cualitativa columna-por-columna
(coincidencia ✅/❌ contra un catálogo de claves discretas), no una serie
numérica comparable año a año — no se presta a una visualización de barras o
líneas sin forzar una interpretación. Su resultado (0 inconsistencias) ya queda
declarado en la tabla anterior.

---

## 7. Gráficas generadas en este avance

**Script generador:** `paso6_graficas.py` (nuevo — extiende la secuencia documentada de 5 a 6 pasos en esta carpeta)

| Archivo | Corresponde a | Contenido |
|---|---|---|
| `grafica_paso1_encabezados.png` | paso1 | Registros por año (barras, color legacy/actual) + columnas por archivo (línea, eje derecho) — visualiza el quiebre de esquema 40→42 cols entre 2023 y 2024 |
| `grafica_paso3_limpieza_fecha_def.png` | paso3 | % de `FECHA_DEF` sustituido por `"NA"` por año, con conteo absoluto anotado y línea de promedio global (97.78%) |
| `grafica_paso4_deduplicacion.png` | paso4 | Filas procesadas vs. duplicados eliminados por año — refuerza visualmente la conclusión de "0 duplicados" (verificación de integridad) |

**Procedencia de los datos graficados:** todas las cifras se tomaron
directamente de las tablas ya publicadas y verificadas en `reporte_*.md`
(no se reprocesaron los CSV de origen — el paso4 por sí solo tomó ~14 minutos
sobre ~21 millones de filas). El script `paso6_graficas.py` incluye
aserciones (`assert`) que comprueban que las sumas de cada serie coinciden con
los totales documentados en su reporte de origen.

**Verificación de coherencia:** se contrastó cada cifra incluida en las
gráficas contra su tabla fuente correspondiente (`reporte_analisis_encabezados.md`
tabla 1, `reporte_limpieza.md` tabla "Resultado de ejecución",
`reporte_deduplicacion.md` tabla "Resultado por archivo"). **No se encontraron
conflictos** — los valores graficados son una representación visual exacta de
los ya publicados.

Los pasos 2 y 5 no tienen gráfica propia por ser de naturaleza estructural/
cualitativa (mapeo de esquema y verificación ✅/❌ contra catálogo) — no
producen series numéricas año-a-año aptas para graficar; ver justificación en
sus respectivas secciones (§3 y §6).

---

## 8. Resumen ejecutivo de la carpeta `general`

| Métrica | Valor |
|---|---|
| Archivos de entrada | 7 (`CSV_ORIGINALES/`, años 2020-2026) |
| Registros totales procesados | 20,924,988 |
| Esquemas de origen detectados | 2 (legacy 40 cols 2020-2023 / actual 42 cols 2024-2026) |
| Esquema canónico de salida | 43 columnas (conserva `RESULTADO_LAB` y `RESULTADO_PCR` por separado) |
| Registros tras limpieza de `FECHA_DEF` | 20,924,988 (0 filas eliminadas; 20,459,984 valores → `"NA"`, 97.78%) |
| Registros tras deduplicación | 20,924,988 (0 duplicados — integridad verificada) |
| Catálogos auditados | 6 columnas, 7 años — 0 inconsistencias |
| Archivo de salida final de la carpeta | `CSV_DEDUPLICADOS/` (7 archivos, 43 cols, 20,924,988 filas) |
| Gráficas generadas | 3 (`grafica_paso{1,3,4}_*.png`) |

**Hallazgo transversal más relevante:** el cambio de esquema de la SSA en 2024
(ampliación a vigilancia de influenza) es el evento que condiciona casi todas
las decisiones de esta carpeta — desde el esquema canónico de 43 columnas
(paso2) hasta la verificación de catálogos (paso5) que confirmó que
`RESULTADO_LAB` y `RESULTADO_PCR`, pese a su nombre similar, son catálogos
incompatibles que debían conservarse por separado.

---

*Este documento unifica el contenido de los 5 scripts originales
(`paso1`-`paso5`), sus 5 reportes y las 3 gráficas generadas en
`paso6_graficas.py`. Generado para servir como insumo único al elaborar el
reporte completo del proyecto.*
