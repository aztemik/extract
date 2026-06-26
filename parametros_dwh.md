# Parámetros de Configuración del Data Warehouse

---

## Parte 1 — Configuración MongoDB

### Motor del DWH
MongoDB Community Server v8.0.23 (Servidor Local)

### Sistema operativo
Ubuntu 24.04 LTS

### Interfaz de gestión
mongosh 2.8.3 / MongoDB Compass

### Autenticación
Deshabilitada para entorno local de desarrollo (`authorization: disabled` en `/etc/mongod.conf`). El servicio corre como demonio del sistema (`systemd`, habilitado al arranque).

### Base de datos
`covid19_queretaro`

### Colección
`registros` (443,837 documentos — entidad 22, Querétaro, 2020-2026)

### Estrategia de carga (ETL)
Extracción directa desde el archivo CSV local `producto1/14_MUNICIPIO_RES_COMPLETO_DIAS.csv` con lectura estándar de Python (`csv.DictReader`) y carga a MongoDB mediante PyMongo (`insert_many`).

### Tamaño de lote de carga
1,000 documentos por operación `insert_many` (sin acumulación completa en RAM).

### Conversiones de tipo aplicadas al insertar

| Campo(s) | Tipo en CSV | Tipo en MongoDB |
|---|---|---|
| `FECHA_INGRESO`, `FECHA_SINTOMAS` | string `YYYY-MM-DD` | `Date` |
| `FECHA_DEF` | string `YYYY-MM-DD` / `"NA"` / `""` | `Date` (fecha válida) · `"NA"` (sin defunción) · `null` (dato faltante) |
| `EDAD` | string numérico | `int` |
| `Días sin atención` | string numérico (siempre presente) | `int` |
| `Días contagio`, `Días atención` | string numérico o `"null"` | `int` o `null` |
| Resto de columnas | string | `string` |

> `FECHA_DEF` preserva sus tres estados semánticos: `Date` para defunciones registradas (9,732 registros), `"NA"` para pacientes confirmados sin defunción (429,047 registros) y `null` para dato faltante en el original (5,058 registros).

### Optimización de índices
No se definió índice en `ID_REGISTRO` porque esa columna fue **eliminada** del dataset en la etapa final del pipeline (Cambio 1 de `producto1/`) al carecer de valor analítico una vez verificada la integridad de filas. La colección no tiene índices secundarios definidos.

### Archivos de configuración (`bdToMongo/`)

| Archivo | Descripción |
|---|---|
| `connection.py` | Conexión al cliente, base de datos y colección — configurable vía variables de entorno (`MONGO_URI`, `MONGO_DB`, `MONGO_COLLECTION`) |
| `insert.py` | Script de carga: lee el CSV, convierte tipos y ejecuta la inserción por lotes |

### Tecnologías utilizadas
Python 3, PyMongo, `csv` (librería estándar).

---

## Parte 2 — Transformaciones aplicadas sobre el CSV

El dataset final (`14_MUNICIPIO_RES_COMPLETO_DIAS.csv`, 443,837 filas · 44 columnas) es el resultado de **7 etapas secuenciales** de transformación sobre los archivos originales publicados por la Secretaría de Salud (SSA). A continuación se documentan todas las modificaciones aplicadas, por etapa.

---

### Etapa 1 — `general/` : Homogeneización y limpieza del universo nacional

**Entrada:** `CSV_ORIGINALES/` — 7 archivos anuales (2020-2026), 20,924,988 registros en total.

#### 1.1 Normalización de esquema (43 columnas canónicas)

Los 7 archivos de origen presentaban **dos esquemas incompatibles**:

| Grupo | Años | Columnas originales |
|---|---|:-:|
| Legacy | 2020-2023 | 40 |
| Actual | 2024-2026 | 42 |

**Transformaciones aplicadas para unificar a 43 columnas:**

- `CLASIFICACION_FINAL` → renombrado a `CLASIFICACION_FINAL_COVID` en archivos 2020-2023 (catálogo de claves 1-7 semánticamente idéntico antes y después de 2024).
- Archivos **legacy (2020-2023):** se agregan tres columnas inexistentes con valor centinela `"NA"`:
  - `RESULTADO_PCR`
  - `RESULTADO_PCR_COINFECCION`
  - `CLASIFICACION_FINAL_FLU`
- Archivos **actuales (2024-2026):** se agrega la columna legacy ausente con valor centinela `"NA"`:
  - `RESULTADO_LAB`

> `RESULTADO_LAB` y `RESULTADO_PCR` se conservan como columnas **separadas** (no fusionadas), porque sus catálogos son incompatibles: `RESULTADO_LAB` usa la clave `97` ("sin muestra"), ausente en `RESULTADO_PCR`, que a su vez codifica subtipos de influenza sin equivalente en `RESULTADO_LAB`.

#### 1.2 Limpieza de `FECHA_DEF`

La SSA codifica la ausencia de defunción con una fecha compuesta solo de `9`s (p. ej. `9999-99-99`). Estas cadenas se reemplazan por `"NA"`.

| Métrica | Valor |
|---|--:|
| Registros totales procesados | 20,924,988 |
| Valores `FECHA_DEF` → `"NA"` | 20,459,984 (97.78%) |
| Filas eliminadas | 0 |

#### 1.3 Deduplicación intra-archivo

Verificación de `ID_REGISTRO` duplicados dentro de cada archivo anual.
**Resultado: 0 duplicados** — los archivos anuales de la SSA son snapshots completos y únicos por caso.

**Salida de la etapa:** `CSV_DEDUPLICADOS/` — 7 archivos, 43 columnas, 20,924,988 registros (ninguno eliminado).

---

### Etapa 2 — `nac_res_22/` : Filtrado por nacimiento o residencia en Querétaro

**Entrada:** `CSV_DEDUPLICADOS/` (20,924,988 registros).
**Criterio de filtrado:** `ENTIDAD_NAC == "22"` OR `ENTIDAD_RES == "22"`

| Métrica | Valor |
|---|--:|
| Registros filtrados | 444,278 (2.12% del universo nacional) |
| Solo nacimiento en Qro. | 21,261 (4.79%) |
| Solo residencia en Qro. | 149,198 (33.58%) |
| Nacimiento y residencia en Qro. | 273,819 (61.63%) |
| Duplicados cross-año eliminados | 5,921 (1.333%) |
| **Registros en producto final** | **438,357** |

Los 5,921 duplicados cross-año provienen de re-publicaciones de la SSA: el mismo `ID_REGISTRO` aparece en el catálogo de dos años distintos porque la SSA actualiza registros anteriores (resultado de laboratorio tardío, corrección diagnóstica) en archivos más recientes. Se conserva la primera aparición (año más antiguo).

---

### Etapa 3 — `um_22/` : Filtrado por unidad médica en Querétaro (rama paralela)

**Entrada:** `CSV_DEDUPLICADOS/` (mismo punto de partida que la etapa 2).
**Criterio:** `ENTIDAD_UM == "22"` AND `ENTIDAD_NAC != "22"` AND `ENTIDAD_RES != "22"`
(pacientes foráneos atendidos en unidades médicas de Querétaro — complemento exacto de la etapa 2, sin solapamiento posible por diseño).

| Métrica | Valor |
|---|--:|
| Registros filtrados (pre-dedup) | 5,710 |
| Duplicados cross-año eliminados | 230 (concentrados en el archivo 2026) |
| **Registros en producto final** | **5,480** |

---

### Etapa 4 — `nac_res_um_suma/` : Validación del total combinado

**No genera CSV.** Suma los productos finales de las etapas 2 y 3 y los compara contra el "maestro" (referencia externa).

| Pipeline | Registros |
|---|--:|
| NAC/RES == 22 | 438,357 |
| UM == 22 | 5,480 |
| **Total combinado** | **443,837** |
| Maestro (referencia externa) | 443,837 |
| **Diferencia** | **0** |

---

### Etapa 5 — `FINAL_CSV/` : Consolidación en archivo único

**Operación:** concatenación directa de los dos productos finales (sin deduplicación adicional — los conjuntos son disjuntos por construcción).

| Métrica | Valor |
|---|--:|
| Registros concatenados | 443,837 |
| Duplicados detectados | 0 (0.0000%) |
| **Archivo de salida** | **`COVID19MEXICO_entidad22_final.csv` · 443,837 filas · 43 cols** |

---

### Etapa 6 — `sequence/` : Traducción de códigos a texto (14 pasos)

**Entrada:** `COVID19MEXICO_entidad22_final.csv` (443,837 filas · 43 cols, valores numéricos de catálogo SSA).

Se aplican **14 reemplazos secuenciales e incrementales** que traducen los códigos numéricos a sus descripciones textuales oficiales. Cada paso genera un archivo CSV intermedio con checkpoint; el proceso puede reanudarse sin reprocesar lo ya completado.

| # | Columna / Grupo | Reemplazos | Estado |
|:-:|---|--:|:-:|
| 1 | `ORIGEN` | 443,837 | ✅ |
| 2 | `SECTOR` | 443,837 | ✅ |
| 3 | `SEXO` | 443,837 | ✅ |
| 4 | `TIPO_PACIENTE` | 443,837 | ✅ |
| 5 | SI/NO (20 columnas) | 8,876,740 | ✅ |
| 6 | `NACIONALIDAD` | 443,837 | ✅ |
| 7 | `RESULTADO_LAB` | 426,487 | ⚠️ 17,350 valores `"NA"`/`""` sin mapeo (esquema canónico — no es error) |
| 8 | `RESULTADO_PCR` | 17,350 | ⚠️ 426,487 valores `"NA"`/`""` sin mapeo (columna no existía en 2020-2023) |
| 9 | `RESULTADO_ANTIGENO` | 443,837 | ✅ |
| 10 | `CLASIFICACION_FINAL_COVID` | 443,837 | ✅ |
| 11 | `CLASIFICACION_FINAL_FLU` | 17,350 | ⚠️ 426,487 valores `"NA"`/`""` sin mapeo (idéntico al paso 8) |
| 12 | Entidades (3 cols) | 1,331,511 | ✅ |
| 13 | `MUNICIPIO_RES` (solo Querétaro) | 417,269 | ✅ |
| 14 | `MUNICIPIO_RES` (resto del país) | 26,568 | ✅ |
| | **Total** | **14,220,134** | |

> Los pasos 7, 8 y 11 muestran valores sin mapeo porque el esquema canónico de 43 columnas unifica dos esquemas originales incompatibles: `RESULTADO_PCR` y `CLASIFICACION_FINAL_FLU` no existían en los archivos 2020-2023 (fueron rellenadas con `"NA"` al normalizar), y `RESULTADO_LAB` fue desactivada a partir de 2024. Los valores sin mapeo se **preservan intactos**, no se eliminan ni se enmascaran.

**Salida:** `14_MUNICIPIO_RES_COMPLETO.csv` — 443,837 filas · 43 columnas, con todos los códigos numéricos traducidos a texto.

---

### Etapa 7 — `producto1/` : Producto analítico final (4 cambios)

**Entrada:** `sequence/14_MUNICIPIO_RES_COMPLETO.csv` (443,837 filas · 43 cols).

#### Cambio 1 — Eliminación de columnas administrativas

| Columna eliminada | Motivo | Columnas resultantes |
|---|---|:-:|
| `FECHA_ACTUALIZACION` | Metadato operativo del sistema SSA, sin valor analítico | 43 → 42 |
| `ID_REGISTRO` | Identificador interno, sin valor analítico una vez verificada la integridad de filas | 42 → 41 |

#### Cambio 2 — Adición de columnas derivadas de intervalos de días

**Archivo de salida:** `14_MUNICIPIO_RES_COMPLETO_DIAS.csv` (41 → 44 columnas).

| Columna nueva | Fórmula | Cobertura | Nulos | Rango |
|---|---|--:|--:|---|
| `Días sin atención` | `FECHA_INGRESO − FECHA_SINTOMAS` | 443,837 (100%) | 0 | [0, 335] |
| `Días contagio` | `FECHA_DEF − FECHA_SINTOMAS` | 9,732 (2.19%) | 434,105 | [−1, 368] |
| `Días atención` | `FECHA_DEF − FECHA_INGRESO` | 9,732 (2.19%) | 434,105 | [−4, 365] |

`Días contagio` y `Días atención` son `null` cuando `FECHA_DEF` no contiene una fecha válida (96.67% de los registros corresponden a pacientes sin defunción registrada). Se preservaron 2 filas con valores negativos (posibles errores de captura en el origen — fila 3099: `Días atención = −4`; fila 438451: `Días contagio = −1`, `Días atención = −1`).

#### Cambio 3 — Totales de defunciones por año (análisis, sin nuevo archivo)

| Año | Defunciones | % |
|:-:|--:|--:|
| 2020 | 3,202 | 32.90% |
| 2021 | 4,518 | 46.42% |
| 2022 | 1,085 | 11.15% |
| 2023 | 406 | 4.17% |
| 2024 | 268 | 2.75% |
| 2025 | 221 | 2.27% |
| 2026 | 32 | 0.33% |
| **Total** | **9,732** | **100%** |

2020 y 2021 concentran el 79.3% de las defunciones (7,720 de 9,732).

#### Cambio 4 — Tasa de mortalidad COVID-19 Querétaro 2020

Fórmula: `Tasa = (defunciones / población) × 1,000` (defunciones por cada 1,000 habitantes).
Denominador: población residente de Querétaro (INEGI 2020), coherente con el filtro por `ENTIDAD_RES`.

| Grupo | Población | Defunciones | Tasa (‰) |
|---|--:|--:|--:|
| General | 2,368,467 | 2,725 | 1.1505 |
| Hombres | 1,156,820 | 1,765 | 1.5257 |
| Mujeres | 1,211,647 | 960 | 0.7923 |

La tasa de mortalidad masculina es ≈1.93 veces la femenina.

---

### Resumen de trazabilidad extremo a extremo

```
20,924,988  registros nacionales originales (CSV_ORIGINALES/, 7 archivos 2020-2026)
     │
     │  general/: normalización 43 cols, limpieza FECHA_DEF, dedup intra-archivo (0 eliminados)
     │
     ├──► 444,278  nac_res_22/: filtro NAC/RES==22 → dedup cross-año −5,921 → 438,357
     └──►   5,710  um_22/:      filtro UM==22 foráneos → dedup cross-año −230  →   5,480
                                                                                      │
                         443,837 = 438,357 + 5,480  (validado contra maestro, Δ = 0) │
                                        │                                             │
                         FINAL_CSV/: concatenación + verificación 0 duplicados        │
                                        │                                             │
                         sequence/: 14 reemplazos de catálogo (14,220,134 celdas)    │
                                        │                                             │
                         producto1/:                                                  │
                           −2 cols administrativas (FECHA_ACTUALIZACION, ID_REGISTRO)│
                           +3 cols derivadas (Días sin atención / contagio / atención)│
                                        │                                             │
                         443,837 filas · 44 columnas                                 ▼
                         14_MUNICIPIO_RES_COMPLETO_DIAS.csv  ← cargado a MongoDB (covid19_queretaro.registros)
```

**Registros en MongoDB:** 443,837 documentos · 44 campos por documento · periodo 2020-2026 · entidad 22 (Querétaro).
