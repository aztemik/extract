# Reporte de Reemplazos — COVID-19 México Entidad 22

**Script:** `sequence/replacements.py` · **Base:** `FINAL_CSV/COVID19MEXICO_entidad22_final.csv` · **Actualizado:** 2026-06-06

---

## Funcionamiento

El script aplica los reemplazos de forma **secuencial e incremental**: cada paso
lee el CSV del paso anterior, transforma una columna y escribe un archivo nuevo.
Los pasos completados quedan registrados en `checkpoints.json` y se omiten
automáticamente en ejecuciones posteriores.

| Acción | Cómo hacerlo |
|--------|--------------|
| Agregar un paso | Añadir entrada a `STEPS` en el script y ejecutar |
| Re-ejecutar un paso | Eliminar su entrada de `checkpoints.json`, borrar el `.csv` y ejecutar |

---

## Resumen

| # | Columna / Grupo | Archivo de salida | Reemplazos | Inesperados | Fecha |
|:-:|-----------------|-------------------|----------:|:-----------:|-------|
| 1 | `ORIGEN` | `01_ORIGEN.csv` | 443,837 | ✅ | 2026-06-04 |
| 2 | `SECTOR` | `02_SECTOR.csv` | 443,837 | ✅ | 2026-06-04 |
| 3 | `SEXO` | `03_SEXO.csv` | 443,837 | ✅ | 2026-06-05 |
| 4 | `TIPO_PACIENTE` | `04_TIPO_PACIENTE.csv` | 443,837 | ✅ | 2026-06-05 |
| 5 | SI_NO (20 cols) | `05_SI_NO.csv` | 8,876,740 | ✅ | 2026-06-05 |
| 6 | `NACIONALIDAD` | `06_NACIONALIDAD.csv` | 443,837 | ✅ | 2026-06-05 |
| 7 | `RESULTADO_LAB` | `07_RESULTADO_LAB.csv` | 426,487 | ⚠️ 2 | 2026-06-05 |
| 8 | `RESULTADO_PCR` | `08_RESULTADO_PCR.csv` | 17,350 | ⚠️ 2 | 2026-06-05 |
| 9 | `RESULTADO_ANTIGENO` | `09_RESULTADO_ANTIGENO.csv` | 443,837 | ✅ | 2026-06-05 |
| 10 | `CLASIFICACION_FINAL_COVID` | `10_CLASIFICACION_FINAL_COVID.csv` | 443,837 | ✅ | 2026-06-05 |
| 11 | `CLASIFICACION_FINAL_FLU` | `11_CLASIFICACION_FINAL_FLU.csv` | 17,350 | ⚠️ 2 | 2026-06-05 |
| 12 | ENTIDADES (3 cols) | `12_ENTIDADES.csv` | 1,331,511 | ✅ | 2026-06-05 |
| 13 | `MUNICIPIO_RES` | `13_MUNICIPIO_RES.csv` | 417,269 | ✅ | 2026-06-05 |
| 14 | `MUNICIPIO_RES` (global) | `14_MUNICIPIO_RES_COMPLETO.csv` | 26,568 | ✅ | 2026-06-06 |

---

## ✅ Paso 1 — `ORIGEN` · 2026-06-04

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | USMER | 156,252 |
| `2` | FUERA DE USMER | 287,585 |
| `99` | NO ESPECIFICADO | — |

**443,837 / 443,837 filas reemplazadas** · 3.2 s · `01_ORIGEN.csv` · ✅ sin valores inesperados · ℹ️ claves sin datos: `99`

---

## ✅ Paso 2 — `SECTOR` · 2026-06-04

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | CRUZ ROJA | 9 |
| `2` | DIF | 2 |
| `3` | ESTATAL | 126 |
| `4` | IMSS | 241,647 |
| `5` | IMSS-BIENESTAR | 77 |
| `6` | ISSSTE | 18,400 |
| `7` | MUNICIPAL | 11 |
| `8` | PEMEX | 206 |
| `9` | PRIVADA | 6,725 |
| `10` | SEDENA | 240 |
| `11` | SEMAR | 39 |
| `12` | SSA | 176,231 |
| `13` | UNIVERSITARIO | 28 |
| `14` | CIJ | — |
| `15` | IMSS Bienestar OPD | 96 |
| `99` | NO ESPECIFICADO | — |

**443,837 / 443,837 filas reemplazadas** · 3.3 s · `02_SECTOR.csv` · ✅ sin valores inesperados · ℹ️ claves sin datos: `14`, `99`

---

## ✅ Paso 3 — `SEXO` · 2026-06-05

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | MUJER | 247,523 |
| `2` | HOMBRE | 196,314 |
| `99` | NO ESPECIFICADO | — |

**443,837 / 443,837 filas reemplazadas** · 3.9 s · `03_SEXO.csv` · ✅ sin valores inesperados · ℹ️ claves sin datos: `99`

---

## ✅ Paso 4 — `TIPO_PACIENTE` · 2026-06-05

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | AMBULATORIO | 401,321 |
| `2` | HOSPITALIZADO | 42,516 |
| `99` | NO ESPECIFICADO | — |

**443,837 / 443,837 filas reemplazadas** · 4.0 s · `04_TIPO_PACIENTE.csv` · ✅ sin valores inesperados · ℹ️ claves sin datos: `99`

---

## ✅ Paso 5 — `SI_NO` (catálogo general SI/NO) · 2026-06-05

**Columnas procesadas (20):** `INTUBADO`, `NEUMONIA`, `EMBARAZO`, `HABLA_LENGUA_INDIG`, `INDIGENA`, `DIABETES`, `EPOC`, `ASMA`, `INMUSUPR`, `HIPERTENSION`, `OTRA_COM`, `CARDIOVASCULAR`, `OBESIDAD`, `RENAL_CRONICA`, `TABAQUISMO`, `OTRO_CASO`, `TOMA_MUESTRA_LAB`, `TOMA_MUESTRA_ANTIGENO`, `MIGRANTE`, `UCI`

### `INTUBADO`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 3,711 |
| `2` | NO | 38,566 |
| `97` | NO APLICA | 401,321 |
| `98` | SE IGNORA | — |
| `99` | NO ESPECIFICADO | 239 |

### `NEUMONIA`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 24,459 |
| `2` | NO | 418,387 |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | — |
| `99` | NO ESPECIFICADO | 991 |

### `EMBARAZO`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 5,534 |
| `2` | NO | 240,816 |
| `97` | NO APLICA | 196,314 |
| `98` | SE IGNORA | 1,173 |
| `99` | NO ESPECIFICADO | — |

### `HABLA_LENGUA_INDIG`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 1,082 |
| `2` | NO | 435,846 |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | — |
| `99` | NO ESPECIFICADO | 6,909 |

### `INDIGENA`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 1,406 |
| `2` | NO | 436,017 |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | — |
| `99` | NO ESPECIFICADO | 6,414 |

### `DIABETES`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 35,933 |
| `2` | NO | 407,427 |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | 477 |
| `99` | NO ESPECIFICADO | — |

### `EPOC`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 3,145 |
| `2` | NO | 440,275 |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | 417 |
| `99` | NO ESPECIFICADO | — |

### `ASMA`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 6,385 |
| `2` | NO | 437,032 |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | 420 |
| `99` | NO ESPECIFICADO | — |

### `INMUSUPR`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 3,435 |
| `2` | NO | 439,990 |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | 412 |
| `99` | NO ESPECIFICADO | — |

### `HIPERTENSION`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 49,931 |
| `2` | NO | 393,492 |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | 414 |
| `99` | NO ESPECIFICADO | — |

### `OTRA_COM`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 6,564 |
| `2` | NO | 436,366 |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | 907 |
| `99` | NO ESPECIFICADO | — |

### `CARDIOVASCULAR`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 4,691 |
| `2` | NO | 438,725 |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | 421 |
| `99` | NO ESPECIFICADO | — |

### `OBESIDAD`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 43,753 |
| `2` | NO | 399,742 |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | 342 |
| `99` | NO ESPECIFICADO | — |

### `RENAL_CRONICA`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 5,673 |
| `2` | NO | 437,745 |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | 419 |
| `99` | NO ESPECIFICADO | — |

### `TABAQUISMO`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 28,320 |
| `2` | NO | 415,088 |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | 429 |
| `99` | NO ESPECIFICADO | — |

### `OTRO_CASO`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 137,502 |
| `2` | NO | 300,277 |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | — |
| `99` | NO ESPECIFICADO | 6,058 |

### `TOMA_MUESTRA_LAB`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 203,258 |
| `2` | NO | 240,579 |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | — |
| `99` | NO ESPECIFICADO | — |

### `TOMA_MUESTRA_ANTIGENO`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 273,682 |
| `2` | NO | 170,155 |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | — |
| `99` | NO ESPECIFICADO | — |

### `MIGRANTE`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 278 |
| `2` | NO | 995 |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | — |
| `99` | NO ESPECIFICADO | 442,564 |

### `UCI`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | SI | 1,187 |
| `2` | NO | 41,090 |
| `97` | NO APLICA | 401,321 |
| `98` | SE IGNORA | — |
| `99` | NO ESPECIFICADO | 239 |

**8,876,740 reemplazos totales** · 6.4 s · `05_SI_NO.csv` · ✅ sin valores inesperados

---

## ✅ Paso 6 — `NACIONALIDAD` · 2026-06-05

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | MEXICANA | 442,004 |
| `2` | EXTRANJERA | 1,833 |
| `99` | NO ESPECIFICADO | — |

**443,837 / 443,837 filas reemplazadas** · 3.8 s · `06_NACIONALIDAD.csv` · ✅ sin valores inesperados · ℹ️ claves sin datos: `99`

---

## ⚠️ Paso 7 — `RESULTADO_LAB` · 2026-06-05

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | POSITIVO A SARS-COV-2 | 80,427 |
| `2` | NO POSITIVO A SARS-COV-2 | 101,054 |
| `3` | RESULTADO PENDIENTE | — |
| `4` | RESULTADO NO ADECUADO | 5,923 |
| `97` | NO APLICA (CASO SIN MUESTRA) | 239,083 |
| `` | ⚠️ SIN MAPEO | 655 |
| `NA` | ⚠️ SIN MAPEO | 16,695 |

**426,487 / 443,837 filas reemplazadas** · 4.0 s · `07_RESULTADO_LAB.csv` · ⚠️ valores sin mapeo conservados: ``, `NA` · ℹ️ claves sin datos: `3`

> **Conclusión:** Los valores sin mapeo no son códigos numéricos del catálogo. "NA" (16,695 registros) fue introducido por el pipeline propio (paso2_normalizar_archivos.py): son los registros de 2024–2026 donde RESULTADO_LAB fue desactivada estructuralmente y reemplazada por RESULTADO_PCR. La cadena vacía "" (655 registros) proviene del CSV fuente original de la SSA (FINAL_CSV/COVID19MEXICO_entidad22_final.csv), presente antes de cualquier transformación del pipeline; no fue introducida por el usuario.

---

## ⚠️ Paso 8 — `RESULTADO_PCR` · 2026-06-05

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | INFLUENZA AH1N1 PMD | 718 |
| `2` | INFLUENZA A H1 | 1 |
| `3` | INFLUENZA A H3 | 942 |
| `4` | INFLUENZA B | 461 |
| `5` | NEGATIVO | 11,074 |
| `6` | MUESTRA NO ADECUADA | 1 |
| `7` | ADENOVIRUS | 16 |
| `8` | PARAINFLUENZA 1 | 3 |
| `9` | PARAINFLUENZA 2 | 2 |
| `10` | PARAINFLUENZA 3 | 47 |
| `11` | VIRUS SINCICIAL RESPIRATORIO | 39 |
| `13` | INFLUENZA A NO SUBTIPIFICADA | 43 |
| `14` | INFLUENZA A H5 | — |
| `17` | MUESTRA RECHAZADA | 162 |
| `20` | VIRUS SINCICIAL RESPIRATORIO A | 23 |
| `21` | VIRUS SINCICIAL RESPIRATORIO B | 13 |
| `22` | CORONA 229E | 5 |
| `23` | CORONA OC43 | 6 |
| `24` | CORONA SARS | — |
| `25` | CORONA NL63 | 9 |
| `26` | CORONA HKU1 | 4 |
| `27` | MUESTRA QUE NO AMPLIFICO | — |
| `28` | ENTEROV//RHINOVIRUS | 146 |
| `29` | METAPNEUMOVIRUS | 30 |
| `30` | MUESTRA SIN AISLAMIENTO | — |
| `32` | PARAINFLUENZA 4 | 2 |
| `33` | MUESTRA SIN CELULAS | — |
| `34` | SARS-CoV-2 | 1,871 |
| `35` | MERS-CoV | — |
| `36` | SARS-CoV | — |
| `37` | BOCAVIRUS | 10 |
| `41` | MUESTRA NO RECIBIDA | — |
| `997` | NO APLICA (CASO SIN MUESTRA) | 1,496 |
| `998` | SIN COINFECCIÓN | — |
| `999` | PENDIENTE | 226 |
| `` | ⚠️ SIN MAPEO | 4,825 |
| `NA` | ⚠️ SIN MAPEO | 421,662 |

**17,350 / 443,837 filas reemplazadas** · 4.1 s · `08_RESULTADO_PCR.csv` · ⚠️ valores sin mapeo conservados: ``, `NA` · ℹ️ claves sin datos: `14`, `24`, `27`, `30`, `33`, `35`, `36`, `41`, `998`

> **Conclusión:** Los valores sin mapeo no son códigos numéricos del catálogo. "NA" (421,662 registros) fue introducido por el pipeline propio (paso2_normalizar_archivos.py): son los registros de 2020–2023 donde RESULTADO_PCR no existía en los archivos legacy y fue rellenada con "NA" al construir el esquema canónico de 43 columnas — patrón espejo de RESULTADO_LAB (que tiene NA en 2024–2026). La cadena vacía "" (4,825 registros) proviene del CSV fuente original de la SSA (FINAL_CSV/COVID19MEXICO_entidad22_final.csv), presente antes de cualquier transformación del pipeline; no fue introducida por el usuario.

---

## ✅ Paso 9 — `RESULTADO_ANTIGENO` · 2026-06-05

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | POSITIVO A SARS-COV-2 | 125,139 |
| `2` | NEGATIVO A SARS-COV-2 | 148,543 |
| `97` | NO APLICA (CASO SIN MUESTRA) | 170,155 |

**443,837 / 443,837 filas reemplazadas** · 4.3 s · `09_RESULTADO_ANTIGENO.csv` · ✅ sin valores inesperados

---

## ✅ Paso 10 — `CLASIFICACION_FINAL_COVID` · 2026-06-05

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `1` | CASO DE COVID-19 CONFIRMADO POR ASOCIACIÓN CLÍNICA EPIDEMIOLÓGICA | 2,988 |
| `2` | CASO DE COVID-19 CONFIRMADO POR COMITÉ DE DICTAMINACIÓN | 106 |
| `3` | CASO DE SARS-COV-2 CONFIRMADO | 201,815 |
| `4` | INVÁLIDO POR LABORATORIO | 87 |
| `5` | NO REALIZADO POR LABORATORIO | 2,433 |
| `6` | CASO SOSPECHOSO | 9,297 |
| `7` | NEGATIVO A SARS-COV-2 | 227,111 |

**443,837 / 443,837 filas reemplazadas** · 4.4 s · `10_CLASIFICACION_FINAL_COVID.csv` · ✅ sin valores inesperados

> **Conclusión:** El Excel contiene dobles espacios en las claves 2 ("COMITÉ DE  DICTAMINACIÓN") y 3 ("SARS-COV-2  CONFIRMADO"). Se usaron los valores proporcionados por el usuario con espacio simple.

---

## ⚠️ Paso 11 — `CLASIFICACION_FINAL_FLU` · 2026-06-05

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `3` | CASO DE INFLUENZA CONFIRMADO | 2,180 |
| `4` | INVÁLIDO POR LABORATORIO | 1 |
| `5` | NO REALIZADO POR LABORATORIO | 162 |
| `6` | CASO SOSPECHOSO | 1,722 |
| `7` | NEGATIVO A INFLUENZA | 13,285 |
| `` | ⚠️ SIN MAPEO | 4,825 |
| `NA` | ⚠️ SIN MAPEO | 421,662 |

**17,350 / 443,837 filas reemplazadas** · 4.5 s · `11_CLASIFICACION_FINAL_FLU.csv` · ⚠️ valores sin mapeo conservados: ``, `NA`

> **Conclusión:** Los valores sin mapeo no son códigos numéricos del catálogo. "NA" (421,662 registros) fue introducido por el pipeline propio (paso2_normalizar_archivos.py): son los registros de 2020–2023 donde esta columna no existía en los archivos legacy — mismo patrón que RESULTADO_PCR. La cadena vacía "" (4,825 registros) proviene del CSV fuente original de la SSA; no fue introducida por el usuario.

---

## ✅ Paso 12 — `ENTIDADES` (catálogo general SI/NO) · 2026-06-05

**Columnas procesadas (3):** `ENTIDAD_UM`, `ENTIDAD_NAC`, `ENTIDAD_RES`

### `ENTIDAD_UM`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `01` | AGUASCALIENTES | 160 |
| `02` | BAJA CALIFORNIA | 490 |
| `03` | BAJA CALIFORNIA SUR | 352 |
| `04` | CAMPECHE | 47 |
| `05` | COAHUILA DE ZARAGOZA | 155 |
| `06` | COLIMA | 126 |
| `07` | CHIAPAS | 43 |
| `08` | CHIHUAHUA | 101 |
| `09` | CIUDAD DE MÉXICO | 12,676 |
| `10` | DURANGO | 68 |
| `11` | GUANAJUATO | 5,205 |
| `12` | GUERRERO | 108 |
| `13` | HIDALGO | 1,053 |
| `14` | JALISCO | 429 |
| `15` | MÉXICO | 2,143 |
| `16` | MICHOACÁN DE OCAMPO | 335 |
| `17` | MORELOS | 263 |
| `18` | NAYARIT | 133 |
| `19` | NUEVO LEÓN | 693 |
| `20` | OAXACA | 79 |
| `21` | PUEBLA | 571 |
| `22` | QUERÉTARO | 414,911 |
| `23` | QUINTANA ROO | 429 |
| `24` | SAN LUIS POTOSÍ | 1,967 |
| `25` | SINALOA | 166 |
| `26` | SONORA | 101 |
| `27` | TABASCO | 115 |
| `28` | TAMAULIPAS | 474 |
| `29` | TLAXCALA | 85 |
| `30` | VERACRUZ DE IGNACIO DE LA LLAVE | 190 |
| `31` | YUCATÁN | 58 |
| `32` | ZACATECAS | 111 |
| `36` | ESTADOS UNIDOS MEXICANOS | — |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | — |
| `99` | NO ESPECIFICADO | — |

### `ENTIDAD_NAC`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `01` | AGUASCALIENTES | 507 |
| `02` | BAJA CALIFORNIA | 408 |
| `03` | BAJA CALIFORNIA SUR | 221 |
| `04` | CAMPECHE | 291 |
| `05` | COAHUILA DE ZARAGOZA | 942 |
| `06` | COLIMA | 337 |
| `07` | CHIAPAS | 2,293 |
| `08` | CHIHUAHUA | 799 |
| `09` | CIUDAD DE MÉXICO | 46,588 |
| `10` | DURANGO | 802 |
| `11` | GUANAJUATO | 17,227 |
| `12` | GUERRERO | 5,841 |
| `13` | HIDALGO | 7,408 |
| `14` | JALISCO | 2,629 |
| `15` | MÉXICO | 23,888 |
| `16` | MICHOACÁN DE OCAMPO | 8,153 |
| `17` | MORELOS | 2,304 |
| `18` | NAYARIT | 511 |
| `19` | NUEVO LEÓN | 987 |
| `20` | OAXACA | 3,010 |
| `21` | PUEBLA | 4,091 |
| `22` | QUERÉTARO | 290,883 |
| `23` | QUINTANA ROO | 389 |
| `24` | SAN LUIS POTOSÍ | 3,544 |
| `25` | SINALOA | 795 |
| `26` | SONORA | 491 |
| `27` | TABASCO | 1,526 |
| `28` | TAMAULIPAS | 2,680 |
| `29` | TLAXCALA | 1,015 |
| `30` | VERACRUZ DE IGNACIO DE LA LLAVE | 10,522 |
| `31` | YUCATÁN | 258 |
| `32` | ZACATECAS | 663 |
| `36` | ESTADOS UNIDOS MEXICANOS | — |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | — |
| `99` | NO ESPECIFICADO | 1,834 |

### `ENTIDAD_RES`

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `01` | AGUASCALIENTES | 166 |
| `02` | BAJA CALIFORNIA | 510 |
| `03` | BAJA CALIFORNIA SUR | 349 |
| `04` | CAMPECHE | 33 |
| `05` | COAHUILA DE ZARAGOZA | 162 |
| `06` | COLIMA | 124 |
| `07` | CHIAPAS | 66 |
| `08` | CHIHUAHUA | 100 |
| `09` | CIUDAD DE MÉXICO | 7,634 |
| `10` | DURANGO | 70 |
| `11` | GUANAJUATO | 6,779 |
| `12` | GUERRERO | 149 |
| `13` | HIDALGO | 1,610 |
| `14` | JALISCO | 502 |
| `15` | MÉXICO | 3,629 |
| `16` | MICHOACÁN DE OCAMPO | 451 |
| `17` | MORELOS | 227 |
| `18` | NAYARIT | 137 |
| `19` | NUEVO LEÓN | 698 |
| `20` | OAXACA | 82 |
| `21` | PUEBLA | 308 |
| `22` | QUERÉTARO | 417,269 |
| `23` | QUINTANA ROO | 482 |
| `24` | SAN LUIS POTOSÍ | 1,126 |
| `25` | SINALOA | 65 |
| `26` | SONORA | 95 |
| `27` | TABASCO | 97 |
| `28` | TAMAULIPAS | 463 |
| `29` | TLAXCALA | 88 |
| `30` | VERACRUZ DE IGNACIO DE LA LLAVE | 209 |
| `31` | YUCATÁN | 61 |
| `32` | ZACATECAS | 96 |
| `36` | ESTADOS UNIDOS MEXICANOS | — |
| `97` | NO APLICA | — |
| `98` | SE IGNORA | — |
| `99` | NO ESPECIFICADO | — |

**1,331,511 reemplazos totales** · 5.0 s · `12_ENTIDADES.csv` · ✅ sin valores inesperados · ℹ️ claves sin datos: `36`, `97`, `98`

---

## ✅ Paso 13 — `MUNICIPIO_RES` (solo cuando `ENTIDAD_RES` == `QUERÉTARO`) · 2026-06-05

> **Condición:** `ENTIDAD_RES` == `QUERÉTARO` → 417,269 filas reemplazadas / 26,568 filas conservadas como código numérico (residen en otra entidad)

| Clave | Descripción | Registros |
|:-----:|-------------|----------:|
| `001` | AMEALCO DE BONFIL | 2,968 |
| `002` | PINAL DE AMOLES | 1,196 |
| `003` | ARROYO SECO | 1,242 |
| `004` | CADEREYTA DE MONTES | 6,288 |
| `005` | COLÓN | 3,630 |
| `006` | CORREGIDORA | 24,272 |
| `007` | EZEQUIEL MONTES | 2,494 |
| `008` | HUIMILPAN | 1,384 |
| `009` | JALPAN DE SERRA | 5,204 |
| `010` | LANDA DE MATAMOROS | 999 |
| `011` | EL MARQUÉS | 21,685 |
| `012` | PEDRO ESCOBEDO | 11,176 |
| `013` | PEÑAMILLER | 905 |
| `014` | QUERÉTARO | 283,493 |
| `015` | SAN JOAQUÍN | 911 |
| `016` | SAN JUAN DEL RÍO | 43,035 |
| `017` | TEQUISQUIAPAN | 4,767 |
| `018` | TOLIMÁN | 1,618 |
| `999` | NO ESPECIFICADO | 2 |

**417,269 / 443,837 filas reemplazadas** · 5.2 s · `13_MUNICIPIO_RES.csv` · ✅ sin valores inesperados

---

## ✅ Paso 14 — `MUNICIPIO_RES` (reemplazo global por entidad) · 2026-06-06

> Las 26,568 filas con código numérico (ENTIDAD_RES distinta de QUERÉTARO) fueron reemplazadas usando la hoja *Catálogo MUNICIPIOS* del archivo `240708 Catalogos.xlsx`. Las 417,269 filas restantes (ENTIDAD_RES == QUERÉTARO) ya tenían nombre de municipio desde el paso 13 y se conservaron sin cambio.

| Entidad | Reemplazos |
|---------|----------:|
| CIUDAD DE MÉXICO | 7,634 |
| GUANAJUATO | 6,779 |
| MÉXICO | 3,629 |
| HIDALGO | 1,610 |
| SAN LUIS POTOSÍ | 1,126 |
| NUEVO LEÓN | 698 |
| BAJA CALIFORNIA | 510 |
| JALISCO | 502 |
| QUINTANA ROO | 482 |
| TAMAULIPAS | 463 |
| MICHOACÁN DE OCAMPO | 451 |
| BAJA CALIFORNIA SUR | 349 |
| PUEBLA | 308 |
| MORELOS | 227 |
| VERACRUZ DE IGNACIO DE LA LLAVE | 209 |
| AGUASCALIENTES | 166 |
| COAHUILA DE ZARAGOZA | 162 |
| GUERRERO | 149 |
| NAYARIT | 137 |
| COLIMA | 124 |
| CHIHUAHUA | 100 |
| TABASCO | 97 |
| ZACATECAS | 96 |
| SONORA | 95 |
| TLAXCALA | 88 |
| OAXACA | 82 |
| DURANGO | 70 |
| CHIAPAS | 66 |
| SINALOA | 65 |
| YUCATÁN | 61 |
| CAMPECHE | 33 |

**26,568 / 443,837 filas reemplazadas** · 4.9 s · `14_MUNICIPIO_RES_COMPLETO.csv` · ✅ sin valores inesperados

---
