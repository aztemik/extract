# Carpeta `sequence` — Unificación de proceso, resultados y gráficas

> Documento de síntesis de la carpeta `sequence/`, **última etapa** del
> pipeline COVID-19 México (2020-2026): aquí se toma el producto final
> consolidado (`FINAL_CSV/COVID19MEXICO_entidad22_final.csv`, 443,837 filas)
> y se reemplazan sus códigos numéricos de catálogo por las descripciones
> textuales oficiales de la SSA, en 14 pasos secuenciales e incrementales.
> Reúne en un solo lugar el contenido del script (`replacements.py`), su
> reporte (`reporte.md`) y las 3 gráficas generadas en este avance
> (`paso2_graficas.py`). Pensado como insumo único para la generación de un
> reporte completo por IA.

---

## 1. Propósito de la carpeta

`sequence/` recibe el **producto final consolidado** del proyecto
(`FINAL_CSV/COVID19MEXICO_entidad22_final.csv`, 443,837 filas · 43 columnas)
y le aplica un catálogo de **14 reemplazos secuenciales** que traducen los
códigos numéricos crudos de la SSA (p. ej. `SEXO == "1"`) a sus descripciones
textuales oficiales (p. ej. `SEXO == "MUJER"`), produciendo así la versión
**legible y lista para análisis/reporte** del dataset.

```
FINAL_CSV/COVID19MEXICO_entidad22_final.csv (443,837 filas · 43 cols, códigos numéricos)
        │
        ▼  [00_base.csv — copia de trabajo]
        │
   paso 1 ORIGEN ──► paso 2 SECTOR ──► paso 3 SEXO ──► paso 4 TIPO_PACIENTE
        │
   paso 5 SI_NO (20 cols) ──► paso 6 NACIONALIDAD ──► paso 7 RESULTADO_LAB
        │
   paso 8 RESULTADO_PCR ──► paso 9 RESULTADO_ANTIGENO ──► paso 10 CLASIFICACION_FINAL_COVID
        │
   paso 11 CLASIFICACION_FINAL_FLU ──► paso 12 ENTIDADES (3 cols)
        │
   paso 13 MUNICIPIO_RES (condicional QRO) ──► paso 14 MUNICIPIO_RES_COMPLETO (global)
        │
        ▼
   14_MUNICIPIO_RES_COMPLETO.csv (443,837 filas · 43 cols, descripciones textuales — PRODUCTO FINAL LEGIBLE)
```

**Entrada:** `FINAL_CSV/COVID19MEXICO_entidad22_final.csv` (443,837 filas)
**Salida final:** `14_MUNICIPIO_RES_COMPLETO.csv` (443,837 filas — mismo total,
sin alterar ni una sola fila; solo se traducen valores de columna)

---

## 2. El script `replacements.py` — arquitectura de checkpoints

**Script:** `replacements.py` · **Reporte:** `reporte.md` (autogenerado)
**Checkpoints:** `checkpoints.json`

### Patrón de procesamiento incremental
El script aplica los reemplazos de forma **secuencial e incremental**: cada
paso lee el CSV de salida del paso anterior (`prev_file`), transforma una
columna (o grupo de columnas) y escribe un archivo nuevo (`NN_NOMBRE.csv`).
Los pasos completados quedan registrados en `checkpoints.json` y se omiten
automáticamente (`[SKIP]`) en ejecuciones posteriores — permite reanudar el
proceso sin reprocesar lo ya hecho, crítico dado que los CSV intermedios
crecen de 62 MB (`00_base.csv`) hasta 144 MB (`14_MUNICIPIO_RES_COMPLETO.csv`).

| Acción | Cómo hacerlo |
|--------|--------------|
| Agregar un paso | Añadir entrada a `STEPS` y ejecutar |
| Re-ejecutar un paso | Eliminar su entrada de `checkpoints.json`, borrar su `.csv` y ejecutar |

### Tres tipos de paso definidos en `STEPS`
| Tipo | Descripción | Ejemplos |
|---|---|---|
| `column` | Reemplazo simple de una sola columna vía diccionario `mapping` | pasos 1-4, 6-11, 13 |
| `columns` | Mismo `mapping` aplicado a una lista de columnas (catálogo compartido) | paso 5 (SI_NO, 20 cols), paso 12 (ENTIDADES, 3 cols) |
| `compound` | Búsqueda compuesta `clave1\|clave2` contra un catálogo plano externo (Excel) | paso 14 (MUNICIPIO_RES_COMPLETO: `ENTIDAD_RES\|MUNICIPIO_RES`) |

Procesamiento por chunks (`CHUNKSIZE = 50_000`, `dtype=str`,
`keep_default_na=False` — preserva cadenas vacías `""` literales en lugar de
convertirlas a `NaN`, decisión clave para el diagnóstico del §4).

El catálogo de municipios del paso 14 se construye una sola vez al importar
(`_build_municipio_flat_catalog()`, lee la hoja *Catálogo MUNICIPIOS* del
Excel `240708 Catalogos.xlsx` y genera `MUNICIPIO_FLAT_CATALOG`, un diccionario
plano `"ENTIDAD|CÓDIGO" → "NOMBRE MUNICIPIO"`).

---

## 3. Resultados — los 14 pasos (verificados, ver tabla "Resumen" de `reporte.md`)

| # | Columna / Grupo | Archivo de salida | Reemplazos | Estado |
|:-:|---|---|--:|:-:|
| 1 | `ORIGEN` | `01_ORIGEN.csv` | 443,837 | ✅ |
| 2 | `SECTOR` | `02_SECTOR.csv` | 443,837 | ✅ |
| 3 | `SEXO` | `03_SEXO.csv` | 443,837 | ✅ |
| 4 | `TIPO_PACIENTE` | `04_TIPO_PACIENTE.csv` | 443,837 | ✅ |
| 5 | SI_NO (20 cols) | `05_SI_NO.csv` | 8,876,740 | ✅ |
| 6 | `NACIONALIDAD` | `06_NACIONALIDAD.csv` | 443,837 | ✅ |
| 7 | `RESULTADO_LAB` | `07_RESULTADO_LAB.csv` | 426,487 | ⚠️ 2 sin mapeo |
| 8 | `RESULTADO_PCR` | `08_RESULTADO_PCR.csv` | 17,350 | ⚠️ 2 sin mapeo |
| 9 | `RESULTADO_ANTIGENO` | `09_RESULTADO_ANTIGENO.csv` | 443,837 | ✅ |
| 10 | `CLASIFICACION_FINAL_COVID` | `10_CLASIFICACION_FINAL_COVID.csv` | 443,837 | ✅ |
| 11 | `CLASIFICACION_FINAL_FLU` | `11_CLASIFICACION_FINAL_FLU.csv` | 17,350 | ⚠️ 2 sin mapeo |
| 12 | ENTIDADES (3 cols) | `12_ENTIDADES.csv` | 1,331,511 | ✅ |
| 13 | `MUNICIPIO_RES` (cond. QRO) | `13_MUNICIPIO_RES.csv` | 417,269 | ✅ |
| 14 | `MUNICIPIO_RES` (global) | `14_MUNICIPIO_RES_COMPLETO.csv` | 26,568 | ✅ |
| | | **Total reemplazos** | **14,220,134** | |

> **Nota:** "reemplazos" cuenta *valores de celda transformados*, no filas — por
> eso pasos como el 5 (20 columnas SI/NO) o el 12 (3 columnas ENTIDAD) superan
> ampliamente las 443,837 filas del archivo: cada fila aporta varios reemplazos,
> uno por columna afectada. Los pasos de una sola columna sin condición (1-4,
> 6, 9, 10) reemplazan exactamente 443,837 — una vez por fila, sin excepción.

### Observación documentada — claves de catálogo con doble espacio (paso 10)
> **Conclusión del reporte:** "El Excel contiene dobles espacios en las claves
> 2 (`COMITÉ DE  DICTAMINACIÓN`) y 3 (`SARS-COV-2  CONFIRMADO`). Se usaron los
> valores proporcionados por el usuario con espacio simple."

---

## 4. El patrón "espejo" legacy/actual en los pasos 7, 8 y 11

Los tres únicos pasos con valores `⚠️ SIN MAPEO` comparten una causa común,
explícitamente diagnosticada en `reporte.md`, y no representan errores del
pipeline sino **artefactos estructurales del esquema canónico de 43 columnas**
(que unifica el esquema legacy de 40 columnas de 2020-2023 con el esquema
actual de 42 columnas de 2024-2026 — ver `general/`).

| Paso | Columna | `""` (vacío) | `NA` | Origen del `NA` |
|---|---|--:|--:|---|
| 7 | `RESULTADO_LAB` | 655 | 16,695 | **2024-2026** — columna desactivada estructuralmente, sustituida por `RESULTADO_PCR` |
| 8 | `RESULTADO_PCR` | 4,825 | 421,662 | **2020-2023** — columna no existía en archivos legacy, rellenada con `"NA"` al construir el esquema canónico |
| 11 | `CLASIFICACION_FINAL_FLU` | 4,825 | 421,662 | **2020-2023** — mismo patrón que `RESULTADO_PCR`, columna no existía en legacy |

**Hallazgo clave:** los pasos 8 y 11 son **numéricamente idénticos**
(4,825 + 421,662 = 426,487 sin mapeo; 17,350 reemplazados; ambos suman
443,837) — el propio reporte lo señala: *"mismo patrón que RESULTADO_PCR"*.
Esto no es coincidencia: ambas columnas fueron introducidas en el esquema
2024-2026 (sentinela) y por tanto **no existen en los registros legacy
2020-2023**, que en ambas quedan marcados como `"NA"`.

En los tres casos, la cadena vacía `""` (655 / 4,825 / 4,825 registros)
**proviene del CSV fuente original de la SSA** —ya presente en
`FINAL_CSV/COVID19MEXICO_entidad22_final.csv` antes de cualquier
transformación de `sequence/`— mientras que `"NA"` fue **introducido por el
propio pipeline** (`general/paso2_normalizar_archivos.py`) al unificar los
esquemas. El script preserva ambos valores sin alterarlos (`mapping.get(x, x)`
devuelve el original si no hay coincidencia), documentándolos como
`⚠️ SIN MAPEO` mas **conservándolos intactos** — comportamiento correcto y
deliberado, no un defecto.

Esta distinción legacy (2020-2023) / actual (2024-2026) es la misma usada de
forma consistente en todo el proyecto (`COLOR_LEGACY` = azul / `COLOR_ACTUAL`
= naranja en las gráficas).

---

## 5. La distribución geográfica de `ENTIDAD_RES` (pasos 12-14)

El paso 12 reemplaza los códigos de entidad en 3 columnas
(`ENTIDAD_UM`, `ENTIDAD_NAC`, `ENTIDAD_RES`); su tabla de `ENTIDAD_RES`
revela que, de las 443,837 filas, **417,269 (94.0%) tienen `ENTIDAD_RES ==
QUERÉTARO`** y las **26,568 restantes (6.0%) corresponden a otras 31
entidades** del país.

Esta misma cifra de 26,568 reaparece, de forma exactamente consistente, en
dos pasos posteriores que la abordan desde ángulos distintos:

- **Paso 13** (`MUNICIPIO_RES`, condicional): reemplaza el municipio **solo**
  cuando `ENTIDAD_RES == QUERÉTARO` → 417,269 filas reemplazadas / 26,568
  filas conservadas como código numérico ("residen en otra entidad").
- **Paso 14** (`MUNICIPIO_RES_COMPLETO`, global): reemplaza esas 26,568 filas
  restantes usando un catálogo compuesto `ENTIDAD|CÓDIGO` externo (Excel
  *Catálogo MUNICIPIOS*), desglosado por entidad de origen (encabezado por
  Ciudad de México con 7,634 y Guanajuato con 6,779).

> **Verificación de coherencia cruzada:** 417,269 + 26,568 = 443,837 (✓ tres
> veces — tabla `ENTIDAD_RES` del paso 12, condición del paso 13 y total del
> paso 14). Las tres fuentes describen el **mismo conjunto de filas** desde
> perspectivas distintas (clasificación por entidad → condición de reemplazo
> → ejecución del reemplazo global) y son perfectamente consistentes entre
> sí — **no se encontró ningún conflicto** en esta cadena de verificación.

---

## 6. Gráficas generadas en este avance

**Script generador:** `paso2_graficas.py` (nuevo — la carpeta solo tenía
`replacements.py`, que se considera implícitamente el "paso 1"; el script de
gráficas extiende la secuencia local a 2 pasos)

| Archivo | Contenido |
|---|---|
| `grafica_resumen_14_pasos.png` | Barras horizontales (escala log) de los 14 pasos por número de reemplazos, coloreadas verde (✅ sin valores inesperados, 11 pasos) vs. rojo (⚠️ valores sin mapeo conservados, pasos 7/8/11) — total: 14,220,134 reemplazos sobre 443,837 filas |
| `grafica_patron_espejo_legacy_actual.png` | Barras agrupadas comparando `""` (gris, origen SSA) vs. `"NA"` (naranja=2024-2026 / azul=2020-2023) en los 3 pasos con valores sin mapeo — evidencia visual de que pasos 8 y 11 son IDÉNTICOS (4,825 + 421,662) |
| `grafica_geografia_entidad_res.png` | Panel doble: (izq.) pastel `ENTIDAD_RES` Querétaro (94.0% · 417,269) vs. resto del país (6.0% · 26,568); (der.) barras horizontales de las top 10 entidades foráneas + resto agrupado, sumando exactamente 26,568 |

**Procedencia de los datos graficados:** todas las cifras absolutas provienen
directamente de la tabla "Resumen" y de las secciones de detalle de los pasos
7, 8, 11, 12, 13 y 14 de `reporte.md`. El script `paso2_graficas.py` incluye
`assert` que comprueban: que los 14 conteos de reemplazo suman 14,220,134;
que exactamente 3 pasos tienen valores inesperados (7, 8, 11); que cada uno
de los pasos 7/8/11 cumple `reemplazados + "" + "NA" == 443,837`; que los
pasos 8 y 11 tienen conteos de `""`/`"NA"` idénticos; que
`417,269 + 26,568 == 443,837`; y que la suma del top-10 de entidades foráneas
más el resto agrupado da exactamente 26,568.

**Verificación de coherencia:** se contrastó cada cifra graficada contra su
tabla fuente en `reporte.md`. **No se encontraron conflictos** — todas las
sumas, desgloses y patrones (incluida la identidad numérica entre los pasos 8
y 11, y la triple coincidencia de 26,568 entre los pasos 12, 13 y 14) cuadran
exactamente entre sí y con el total de 443,837 filas heredado de `FINAL_CSV/`.

---

## 7. Resumen ejecutivo de la carpeta `sequence`

| Métrica | Valor |
|---|---|
| Archivo de entrada | `FINAL_CSV/COVID19MEXICO_entidad22_final.csv` (443,837 filas · 43 cols, códigos numéricos) |
| Archivo de salida final | `14_MUNICIPIO_RES_COMPLETO.csv` (443,837 filas · 43 cols, descripciones textuales) |
| Pasos de reemplazo aplicados | 14 (secuenciales e incrementales, con checkpoints) |
| Reemplazos totales (celdas transformadas) | 14,220,134 |
| Pasos sin valores inesperados | 11 de 14 (✅) |
| Pasos con valores sin mapeo conservados | 3 de 14 (⚠️ pasos 7, 8, 11 — patrón "espejo" legacy/actual, diagnosticado y documentado, no es un error) |
| Distribución `ENTIDAD_RES` | 417,269 (94.0%) Querétaro · 26,568 (6.0%) otras 31 entidades |
| Gráficas generadas | 3 (`grafica_resumen_14_pasos`, `grafica_patron_espejo_legacy_actual`, `grafica_geografia_entidad_res`) |
| Conflictos detectados | **Ninguno** — todas las cifras graficadas cuadran exactamente con `reporte.md` y entre sí |

**Hallazgo transversal más relevante:** esta carpeta cierra el pipeline de
datos completo — toma el producto final consolidado y verificado de
`FINAL_CSV/` (443,837 filas, coincidencia exacta con el maestro) y lo
convierte en su **versión legible para análisis y reporte**, sin alterar ni
una sola fila (el total se mantiene en 443,837 a lo largo de los 14 pasos).
Los únicos "huecos" del catálogo (`⚠️` en 3 pasos) están completamente
explicados por una causa estructural única —la coexistencia de los esquemas
legacy (2020-2023, 40 cols) y actual (2024-2026, 42 cols) dentro del esquema
canónico de 43 columnas— y quedan preservados intactos, no enmascarados ni
eliminados. El dataset queda listo, íntegro y completamente trazable de
extremo a extremo: desde los 20,924,988 registros nacionales originales hasta
las 443,837 filas legibles de la entidad 22 (Querétaro).

---

*Este documento unifica el contenido del script `replacements.py`, su reporte
autogenerado `reporte.md` (14 pasos) y las 3 gráficas generadas en
`paso2_graficas.py`. Generado para servir como insumo único al elaborar el
reporte completo del proyecto — y como cierre del pipeline de datos
COVID-19 México (2020-2026), entidad 22.*
