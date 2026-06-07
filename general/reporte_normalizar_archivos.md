# Reporte: Normalización de Esquema — COVID-19 México (2020–2026)

**Script:** `paso2_normalizar_archivos.py`
**Depende de:** `reporte_analisis_encabezados.md` (paso1)
**Salida:** `CSV_NORMALIZADOS/` — 7 archivos, **43 columnas** cada uno

---

## Problema

Los 7 archivos fuente no tienen el mismo esquema de columnas. El análisis de
encabezados (paso1) detectó dos grupos incompatibles:

| Grupo     | Archivos         | Columnas | Diferencia respecto al otro grupo              |
|-----------|------------------|:--------:|------------------------------------------------|
| Legacy    | 2020, 2021, 2022, 2023 | 40  | Usa `RESULTADO_LAB` y `CLASIFICACION_FINAL`    |
| Actual    | 2024, 2025, 2026 | 42       | Usa `RESULTADO_PCR`, `RESULTADO_PCR_COINFECCION`, `CLASIFICACION_FINAL_COVID`, `CLASIFICACION_FINAL_FLU` |

Concatenar los archivos directamente produciría un DataFrame con **44 columnas**
(unión de ambos esquemas), con valores `NaN` en las columnas que no existen en
cada grupo — dato inválido que contaminaría el análisis posterior.

---

## Causa del cambio de esquema en la SSA

A partir de 2024, la Secretaría de Salud amplió la vigilancia epidemiológica
para incluir **influenza** junto a COVID-19. Esto implicó:

- Crear `RESULTADO_PCR` como sucesor de `RESULTADO_LAB` (el resultado ya era PCR, ahora el nombre lo hace explícito)
- Agregar `RESULTADO_PCR_COINFECCION` (resultado de PCR para influenza en el mismo paciente)
- Renombrar `CLASIFICACION_FINAL` → `CLASIFICACION_FINAL_COVID` (desambiguación por patógeno)
- Agregar `CLASIFICACION_FINAL_FLU` (clasificación diagnóstica de influenza)

---

## Corrección aplicada respecto a la decisión original

### Por qué NO se renombra RESULTADO_LAB → RESULTADO_PCR

Una decisión inicial del pipeline renombraba `RESULTADO_LAB` a `RESULTADO_PCR`
para unificar el nombre de columna. El análisis de catálogos (`paso5_auditoria_catalogos.py`)
reveló que esto produce una **mezcla silenciosa de catálogos incompatibles**:

| Clave | En RESULTADO_LAB (2020–2023)         | En RESULTADO_PCR (2024–2026)  |
|------:|--------------------------------------|-------------------------------|
| 1     | POSITIVO A SARS-COV-2                | INFLUENZA AH1N1 PMD           |
| 2     | NO POSITIVO A SARS-COV-2             | INFLUENZA A H1                |
| 3     | RESULTADO PENDIENTE                  | INFLUENZA A H3                |
| 4     | RESULTADO NO ADECUADO                | INFLUENZA B                   |
| 97    | NO APLICA (CASO SIN MUESTRA)         | _(no existe; usa 997)_        |

El valor discriminante clave es `97`: pertenece al catálogo de `RESULTADO_LAB`
pero **no existe** en `RESULTADO_PCR` (que usa `997`). Su presencia en datos
2020–2023 bajo el nombre `RESULTADO_PCR` era la señal del problema.

### Por qué SÍ se renombra CLASIFICACION_FINAL → CLASIFICACION_FINAL_COVID

A diferencia de `RESULTADO_LAB/PCR`, el análisis confirma que los valores 1–7
de `CLASIFICACION_FINAL` (2020–2023) son semánticamente idénticos a los de
`CLASIFICACION_FINAL_COVID` (2024–2026). El cambio de nombre fue únicamente de
desambiguación por patógeno, no un rediseño del esquema de clasificación.

> **Nota:** el catálogo `240708 Catalogos.xlsx` no incluye una hoja con el
> nombre legacy `CLASIFICACION_FINAL`, solo la hoja `Cat CLASIFICACION_FINAL_COVID`.
> Por lo tanto, **no es posible verificar formalmente** desde ese archivo si los
> valores 1–7 tenían el mismo significado antes de 2024.
>
> Sin embargo, la **hipótesis razonable es que sí**, dado que:
> 1. La nota en el catálogo solo señala el cambio de `RESULTADO_LAB`, **no de `CLASIFICACION_FINAL`**.
> 2. Los datos de todos los años muestran los mismos rangos de valores (1–7).
> 3. El cambio fue de desambiguación por patógeno, no de rediseño conceptual.

---

## Solución aplicada

Se toma un **esquema canónico de 43 columnas** que conserva ambas columnas
de laboratorio PCR, colocando `"NA"` donde el dato no aplica estructuralmente:

### Transformaciones para 2020–2023

```
CLASIFICACION_FINAL          →  CLASIFICACION_FINAL_COVID  (renombrado)
RESULTADO_LAB                →  conservado sin cambios
RESULTADO_PCR                =  "NA"  (columna no existía en archivos legacy)
RESULTADO_PCR_COINFECCION    =  "NA"  (columna no existía en archivos legacy)
CLASIFICACION_FINAL_FLU      =  "NA"  (columna no existía en archivos legacy)
```

### Transformaciones para 2024–2026

```
RESULTADO_LAB                =  "NA"  (columna legacy no presente en estos archivos)
```

El resto de columnas ya tiene el esquema correcto; solo se reordena al canónico.

---

## Esquema canónico de 43 columnas

| Pos | Columna                    | Bloque               | Presente en        |
|:---:|----------------------------|----------------------|--------------------|
|  1  | FECHA_ACTUALIZACION        | Identificación       | todos              |
|  2  | ID_REGISTRO                | Identificación       | todos              |
|  3  | ORIGEN                     | Identificación       | todos              |
|  4  | SECTOR                     | Identificación       | todos              |
|  5  | ENTIDAD_UM                 | Identificación       | todos              |
|  6  | SEXO                       | Paciente             | todos              |
|  7  | ENTIDAD_NAC                | Paciente             | todos              |
|  8  | ENTIDAD_RES                | Paciente             | todos              |
|  9  | MUNICIPIO_RES              | Paciente             | todos              |
| 10  | TIPO_PACIENTE              | Paciente             | todos              |
| 11  | FECHA_INGRESO              | Fechas               | todos              |
| 12  | FECHA_SINTOMAS             | Fechas               | todos              |
| 13  | FECHA_DEF                  | Fechas               | todos              |
| 14  | INTUBADO                   | Condición clínica    | todos              |
| 15  | NEUMONIA                   | Condición clínica    | todos              |
| 16  | EDAD                       | Demografía           | todos              |
| 17  | NACIONALIDAD               | Demografía           | todos              |
| 18  | EMBARAZO                   | Demografía           | todos              |
| 19  | HABLA_LENGUA_INDIG         | Demografía           | todos              |
| 20  | INDIGENA                   | Demografía           | todos              |
| 21  | DIABETES                   | Comorbilidades       | todos              |
| 22  | EPOC                       | Comorbilidades       | todos              |
| 23  | ASMA                       | Comorbilidades       | todos              |
| 24  | INMUSUPR                   | Comorbilidades       | todos              |
| 25  | HIPERTENSION               | Comorbilidades       | todos              |
| 26  | OTRA_COM                   | Comorbilidades       | todos              |
| 27  | CARDIOVASCULAR             | Comorbilidades       | todos              |
| 28  | OBESIDAD                   | Comorbilidades       | todos              |
| 29  | RENAL_CRONICA              | Comorbilidades       | todos              |
| 30  | TABAQUISMO                 | Comorbilidades       | todos              |
| 31  | OTRO_CASO                  | Comorbilidades       | todos              |
| 32  | TOMA_MUESTRA_LAB           | Laboratorio PCR      | todos              |
| 33  | RESULTADO_LAB              | Laboratorio PCR      | datos 2020-2023 / "NA" en 2024-2026 |
| 34  | RESULTADO_PCR              | Laboratorio PCR      | "NA" en 2020-2023 / datos 2024-2026 |
| 35  | RESULTADO_PCR_COINFECCION  | Laboratorio PCR      | "NA" en 2020-2023 / datos 2024-2026 |
| 36  | TOMA_MUESTRA_ANTIGENO      | Laboratorio Antígeno | todos              |
| 37  | RESULTADO_ANTIGENO         | Laboratorio Antígeno | todos              |
| 38  | CLASIFICACION_FINAL_COVID  | Clasificación        | todos (renombrado de CLASIFICACION_FINAL en 2020-2023) |
| 39  | CLASIFICACION_FINAL_FLU    | Clasificación        | "NA" en 2020-2023 / datos 2024-2026 |
| 40  | MIGRANTE                   | Migración            | todos              |
| 41  | PAIS_NACIONALIDAD          | Migración            | todos              |
| 42  | PAIS_ORIGEN                | Migración            | todos              |
| 43  | UCI                        | Hospitalización      | todos              |

---

## Por qué procesamiento por chunks

Los 7 archivos suman **20,924,988 registros**. Cargar todos en memoria
simultáneamente supera los 16 GB RAM disponibles (problema documentado en
`reporte_pipeline_covid19.md`). La lectura en chunks de 50,000 filas mantiene
el consumo estable en ~81 MB.

---

## Resultado esperado

| Métrica                        | Valor              |
|--------------------------------|--------------------|
| Archivos de entrada            | 7 (CSV_ORIGINALES) |
| Archivos de salida             | 7 (CSV_NORMALIZADOS) |
| Columnas por archivo de salida | **43**             |
| Registros totales              | 20,924,988         |
| Archivos 2020-2023 modificados | renombrado CLASIFICACION_FINAL + 3 columnas "NA" insertadas |
| Archivos 2024-2026 modificados | columna RESULTADO_LAB = "NA" + reordenamiento canónico |
