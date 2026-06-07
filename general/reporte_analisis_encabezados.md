# Reporte: Análisis de Encabezados — COVID-19 México (2020–2026)

**Script:** `paso1_analisis_encabezados.py`
**Salida CSV:** `reporte_encabezados.csv`

---

## 1. Columnas y filas por archivo

| Archivo                  | Columnas | Registros    |
|--------------------------|:--------:|-------------:|
| COVID19MEXICO 2020.csv   |    40    |  3,868,396   |
| COVID19MEXICO 2021.csv   |    40    |  8,830,345   |
| COVID19MEXICO 2022.csv   |    40    |  6,451,944   |
| COVID19MEXICO 2023.csv   |    40    |  1,222,219   |
| COVID19MEXICO 2024.csv   |    42    |    177,618   |
| COVID19MEXICO 2025.csv   |    42    |    157,142   |
| COVID19MEXICO 2026.csv   |    42    |    217,324   |
| **Total**                |          | **20,924,988** |

---

## 2. Columnas comunes a los 7 archivos (38 columnas)

| #  | Columna               | #  | Columna               |
|----|-----------------------|----|-----------------------|
|  1 | ASMA                  | 20 | NACIONALIDAD          |
|  2 | CARDIOVASCULAR        | 21 | NEUMONIA              |
|  3 | DIABETES              | 22 | OBESIDAD              |
|  4 | EDAD                  | 23 | ORIGEN                |
|  5 | EMBARAZO              | 24 | OTRO_CASO             |
|  6 | ENTIDAD_NAC           | 25 | OTRA_COM              |
|  7 | ENTIDAD_RES           | 26 | PAIS_NACIONALIDAD     |
|  8 | ENTIDAD_UM            | 27 | PAIS_ORIGEN           |
|  9 | EPOC                  | 28 | RENAL_CRONICA         |
| 10 | FECHA_ACTUALIZACION   | 29 | RESULTADO_ANTIGENO    |
| 11 | FECHA_DEF             | 30 | SECTOR                |
| 12 | FECHA_INGRESO         | 31 | SEXO                  |
| 13 | FECHA_SINTOMAS        | 32 | TABAQUISMO            |
| 14 | HABLA_LENGUA_INDIG    | 33 | TIPO_PACIENTE         |
| 15 | HIPERTENSION          | 34 | TOMA_MUESTRA_ANTIGENO |
| 16 | ID_REGISTRO           | 35 | TOMA_MUESTRA_LAB      |
| 17 | INDIGENA              | 36 | UCI                   |
| 18 | INMUSUPR              | 37 | INTUBADO              |
| 19 | MIGRANTE              | 38 | MUNICIPIO_RES         |

---

## 3. Columnas que aparecen solo en algunos archivos (6 columnas)

| Columna                    | Presente en           | Ausente en            |
|----------------------------|-----------------------|-----------------------|
| `RESULTADO_LAB`            | 2020, 2021, 2022, 2023 | 2024, 2025, 2026     |
| `CLASIFICACION_FINAL`      | 2020, 2021, 2022, 2023 | 2024, 2025, 2026     |
| `RESULTADO_PCR`            | 2024, 2025, 2026      | 2020, 2021, 2022, 2023 |
| `RESULTADO_PCR_COINFECCION`| 2024, 2025, 2026      | 2020, 2021, 2022, 2023 |
| `CLASIFICACION_FINAL_COVID`| 2024, 2025, 2026      | 2020, 2021, 2022, 2023 |
| `CLASIFICACION_FINAL_FLU`  | 2024, 2025, 2026      | 2020, 2021, 2022, 2023 |

---

## 4. Posibles columnas renombradas (3 pares detectados)

Umbral de similitud mínimo: **0.70**

| Columna (2020–2023)     | Columna (2024–2026)          | Similitud |
|-------------------------|------------------------------|:---------:|
| `RESULTADO_LAB`         | `RESULTADO_PCR`              |   0.769   |
| `CLASIFICACION_FINAL`   | `CLASIFICACION_FINAL_COVID`  |   0.864   |
| `CLASIFICACION_FINAL`   | `CLASIFICACION_FINAL_FLU`    |   0.905   |

### Interpretación

A partir de 2024, la SSA amplió la vigilancia epidemiológica para incluir **influenza**, lo que motivó los siguientes cambios de esquema:

- `RESULTADO_LAB` → `RESULTADO_PCR` (renombrado) + `RESULTADO_PCR_COINFECCION` (nueva columna para coinfección COVID/influenza)
- `CLASIFICACION_FINAL` → `CLASIFICACION_FINAL_COVID` + `CLASIFICACION_FINAL_FLU` (desagregada por patógeno)

Los archivos 2020–2023 tienen **40 columnas**; los de 2024–2026 tienen **42 columnas** por estas 2 columnas adicionales netas.
