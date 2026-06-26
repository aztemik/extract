# Tipos y Fuentes de Datos

La integridad del análisis epidemiológico realizado se fundamenta en la utilización de fuentes
oficiales de datos abiertos, asegurando la trazabilidad y veracidad de la información procesada
a lo largo de las 7 etapas del pipeline COVID-19 México (2020-2026), entidad 22 (Querétaro).

---

## 1. Fuentes de datos

### Datos Abiertos de la SSA

Los registros epidemiológicos provienen directamente del portal de Datos Abiertos de la
Secretaría de Salud de México (SSA), específicamente del Sistema de Vigilancia Epidemiológica
de Enfermedades Respiratorias Virales (SISVER).

**Repositorio:** https://www.gob.mx/salud/documentos/datos-abiertos-152127

#### Archivos utilizados

| Recurso | Descripción |
|---|---|
| **Base de Datos 22/06/2026** | Corte vigente al momento del análisis — archivo ZIP con el CSV del año en curso (2026) |
| **Bases Históricas** | Cortes anuales cerrados 2020, 2021, 2022, 2023, 2024 y 2025 — un archivo ZIP por año |
| **Diccionario de Datos** | Documento técnico oficial que detalla la estructura, tipo y longitud de cada variable presente en los CSV |

#### 7 archivos CSV descargados (uno por año)

| Año | Registros | Columnas originales | Esquema |
|:--:|--:|:-:|---|
| 2020 | 3,868,396 | 40 | Legacy |
| 2021 | 8,830,345 | 40 | Legacy |
| 2022 | 6,451,944 | 40 | Legacy |
| 2023 | 1,222,219 | 40 | Legacy |
| 2024 | 177,618 | 42 | Actual |
| 2025 | 157,142 | 42 | Actual |
| 2026 | 217,324 | 42 | Actual |
| **Total** | **20,924,988** | | |

> A partir de 2024 la SSA amplió el esquema de 40 a 42 columnas para incluir la vigilancia
> de Influenza junto a COVID-19, incorporando `RESULTADO_PCR`, `RESULTADO_PCR_COINFECCION`
> y `CLASIFICACION_FINAL_FLU`, y renombrando `CLASIFICACION_FINAL` a `CLASIFICACION_FINAL_COVID`.
> El pipeline normaliza ambos esquemas a un esquema canónico de 43 columnas.

---

### Catálogos oficiales

Para la correcta interpretación y traducción de las variables codificadas dentro de los archivos
CSV, se utilizan los catálogos técnicos proporcionados por la misma autoridad sanitaria:

| Archivo | Contenido |
|---|---|
| `240708 Catalogos.xlsx` | 13 tablas maestras con la definición de los valores numéricos de catálogo (entidades, municipios, resultados de laboratorio, clasificaciones diagnósticas, etc.) |
| Diccionario de Datos (SSA) | Detalla la estructura, tipo y longitud de cada variable — usado como referencia para el diseño del esquema canónico de 43 columnas |

Los catálogos se aplicaron en la etapa `sequence/` del pipeline mediante 14 pasos secuenciales
de reemplazo, traduciendo 14,220,134 valores numéricos a sus descripciones textuales oficiales.

---

## 2. Tipos de datos y características

El tipo de dato se documenta en dos niveles: **en el CSV final** (`14_MUNICIPIO_RES_COMPLETO_DIAS.csv`,
producto analítico, 443,837 filas · 44 columnas) y **en MongoDB** (colección `registros`,
base de datos `covid19_queretaro`), donde se aplican conversiones de tipo al insertar.

---

### 2.1 String descriptivo (texto oficial de catálogo SSA)

**En CSV:** cadena de texto · **En MongoDB:** `string`

Columnas donde los códigos numéricos originales fueron sustituidos por sus descripciones
textuales oficiales durante la etapa `sequence/` (14 reemplazos de catálogo):

| Grupo | Columnas |
|---|---|
| Origen y sector | `ORIGEN`, `SECTOR` |
| Datos del paciente | `SEXO`, `TIPO_PACIENTE`, `NACIONALIDAD`, `EMBARAZO`, `MIGRANTE` |
| Geografía | `ENTIDAD_UM`, `ENTIDAD_NAC`, `ENTIDAD_RES`, `MUNICIPIO_RES` |
| Comorbilidades (20 cols) | `INTUBADO`, `NEUMONIA`, `HABLA_LENGUA_INDIG`, `INDIGENA`, `DIABETES`, `EPOC`, `ASMA`, `INMUSUPR`, `HIPERTENSION`, `OTRA_COM`, `CARDIOVASCULAR`, `OBESIDAD`, `RENAL_CRONICA`, `TABAQUISMO`, `OTRO_CASO`, `TOMA_MUESTRA_LAB`, `TOMA_MUESTRA_ANTIGENO`, `UCI` |
| Resultados y clasificación | `RESULTADO_LAB`, `RESULTADO_ANTIGENO`, `CLASIFICACION_FINAL_COVID` |

**Ejemplo de valores:** `"USMER"`, `"SSA"`, `"QUERÉTARO"`, `"HOMBRE"`, `"AMBULATORIO"`, `"POSITIVO A SARS-COV-2"`, `"CASO DE SARS-COV-2 CONFIRMADO"`

---

### 2.2 String con valor centinela `"NA"` (esquema dual legacy/actual)

**En CSV:** `"NA"` o `""` · **En MongoDB:** `string "NA"` o `null`

Tres columnas presentan `"NA"` como valor estructural — no es un error, sino el resultado de
unificar dos esquemas incompatibles (legacy 2020-2023 y actual 2024-2026) en el esquema
canónico de 43 columnas:

| Columna | `"NA"` corresponde a | Filas con `"NA"` |
|---|---|--:|
| `RESULTADO_PCR` | Años 2020-2023 — columna no existía en el esquema legacy | 421,662 |
| `RESULTADO_PCR_COINFECCION` | Años 2020-2023 — misma causa | 421,662 |
| `CLASIFICACION_FINAL_FLU` | Años 2020-2023 — misma causa | 421,662 |

Adicionalmente, `RESULTADO_LAB` contiene `"NA"` para los años 2024-2026 (16,695 registros),
ya que esa columna fue desactivada al introducir `RESULTADO_PCR`.

---

### 2.3 String de texto libre (sin codificación)

**En CSV:** cadena de texto libre · **En MongoDB:** `string`

| Columna | Observación |
|---|---|
| `PAIS_NACIONALIDAD` | Nombre del país en texto libre (ej. `"México"`, `"Estados Unidos de América"`) |
| `PAIS_ORIGEN` | Nombre del país o código `"97"` para México |

---

### 2.4 Fecha (Date)

**En CSV:** string formato `YYYY-MM-DD` · **En MongoDB:** tipo `Date`

| Columna | Cobertura | Valores posibles en MongoDB |
|---|---|---|
| `FECHA_INGRESO` | 100% (443,837 registros) | `Date` — siempre válida |
| `FECHA_SINTOMAS` | 100% (443,837 registros) | `Date` — siempre válida |
| `FECHA_DEF` | Mixta (ver tabla) | `Date` · `"NA"` · `null` |

**Estados de `FECHA_DEF`:**

| Estado en CSV | Filas | % | Valor en MongoDB |
|---|--:|--:|---|
| Fecha válida (`YYYY-MM-DD`) | 9,732 | 2.19% | `Date` |
| `"NA"` (paciente no murió) | 429,047 | 96.67% | `"NA"` (string) |
| `""` (dato faltante en origen) | 5,058 | 1.14% | `null` |

> En los archivos CSV originales de la SSA, la ausencia de defunción se codificaba como
> `"9999-99-99"`. La etapa `general/paso3_limpieza.py` del pipeline sustituyó esos valores
> por `"NA"` (20,459,984 registros a nivel nacional, 97.78% del total).

---

### 2.5 Entero (Integer)

**En CSV:** string numérico · **En MongoDB:** `int`

| Columna | Rango | Observación |
|---|---|---|
| `EDAD` | 0 – 120 | Siempre presente; originalmente string en el CSV |

---

### 2.6 Entero o nulo (Integer / null) — columnas derivadas

**En CSV:** string numérico o literal `"null"` · **En MongoDB:** `int` o `null`

Columnas calculadas en la etapa `producto1/` (Cambio 2) como diferencias entre fechas:

| Columna | Fórmula | Cobertura | Nulos | Rango |
|---|---|--:|--:|---|
| `Días sin atención` | `FECHA_INGRESO − FECHA_SINTOMAS` | 443,837 (100%) | 0 | [0, 335] |
| `Días contagio` | `FECHA_DEF − FECHA_SINTOMAS` | 9,732 (2.19%) | 434,105 | [−1, 368] |
| `Días atención` | `FECHA_DEF − FECHA_INGRESO` | 9,732 (2.19%) | 434,105 | [−4, 365] |

`Días contagio` y `Días atención` son `null` cuando `FECHA_DEF` no contiene una fecha válida.
Se preservaron 2 registros con valores negativos (posibles errores de captura en el origen SSA):
fila 3,099 (`Días atención = −4`) y fila 438,451 (`Días contagio = −1`, `Días atención = −1`).

---

### 2.7 ObjectId de MongoDB (identificador interno)

**En MongoDB:** tipo `ObjectId` · **En CSV:** no existe

| Campo | Observación |
|---|---|
| `_id` | Generado automáticamente por MongoDB al insertar cada documento. No proviene del CSV ni del pipeline — es el identificador interno de la colección. |

> El campo `ID_REGISTRO` original de la SSA (identificador del caso en el sistema de vigilancia)
> fue **eliminado** en la etapa `producto1/` (Cambio 1) al carecer de valor analítico una vez
> verificada la integridad de filas a lo largo del pipeline. Por ello, `_id` de MongoDB es el
> único identificador presente en la base de datos.

---

## 3. Resumen consolidado de tipos

| Tipo | En CSV | En MongoDB | Columnas |
|---|---|---|---|
| String descriptivo (catálogo SSA) | string texto | `string` | 37 columnas traducidas |
| String centinela `"NA"` | `"NA"` / `""` | `"NA"` / `null` | `RESULTADO_PCR`, `RESULTADO_PCR_COINFECCION`, `CLASIFICACION_FINAL_FLU`, `RESULTADO_LAB` |
| String texto libre | string texto | `string` | `PAIS_NACIONALIDAD`, `PAIS_ORIGEN` |
| Fecha | `YYYY-MM-DD` | `Date` | `FECHA_INGRESO`, `FECHA_SINTOMAS`, `FECHA_DEF`* |
| Entero | string numérico | `int` | `EDAD` |
| Entero o nulo | string numérico / `"null"` | `int` / `null` | `Días sin atención`, `Días contagio`, `Días atención` |
| ObjectId (interno MongoDB) | — | `ObjectId` | `_id` |

*`FECHA_DEF` se almacena como `Date` solo cuando contiene una fecha válida; `"NA"` y `""` se almacenan como `string "NA"` y `null` respectivamente.
