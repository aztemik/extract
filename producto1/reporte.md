# Reporte de transformaciones — producto1

## Archivo de origen

| Campo | Valor |
|-------|-------|
| Ruta original | `sequence/14_MUNICIPIO_RES_COMPLETO.csv` |
| Filas (incluyendo encabezado) | 443 838 |
| Columnas originales | 43 |

---

## Cambio 1 — Eliminación de columnas

**Fecha:** 2026-06-06  
**Archivo modificado:** `producto1/14_MUNICIPIO_RES_COMPLETO.csv`

### Columnas eliminadas

| Columna | Motivo |
|---------|--------|
| `FECHA_ACTUALIZACION` | Columna de metadatos administrativos, no relevante para el análisis |
| `ID_REGISTRO` | Identificador interno, no requerido en el producto final |

### Resultado

| Métrica | Antes | Después |
|---------|-------|---------|
| Columnas | 43 | 41 |
| Filas de datos | 443 837 | 443 837 |

### Columnas resultantes (41)

`ORIGEN`, `SECTOR`, `ENTIDAD_UM`, `SEXO`, `ENTIDAD_NAC`, `ENTIDAD_RES`, `MUNICIPIO_RES`, `TIPO_PACIENTE`, `FECHA_INGRESO`, `FECHA_SINTOMAS`, `FECHA_DEF`, `INTUBADO`, `NEUMONIA`, `EDAD`, `NACIONALIDAD`, `EMBARAZO`, `HABLA_LENGUA_INDIG`, `INDIGENA`, `DIABETES`, `EPOC`, `ASMA`, `INMUSUPR`, `HIPERTENSION`, `OTRA_COM`, `CARDIOVASCULAR`, `OBESIDAD`, `RENAL_CRONICA`, `TABAQUISMO`, `OTRO_CASO`, `TOMA_MUESTRA_LAB`, `RESULTADO_LAB`, `RESULTADO_PCR`, `RESULTADO_PCR_COINFECCION`, `TOMA_MUESTRA_ANTIGENO`, `RESULTADO_ANTIGENO`, `CLASIFICACION_FINAL_COVID`, `CLASIFICACION_FINAL_FLU`, `MIGRANTE`, `PAIS_NACIONALIDAD`, `PAIS_ORIGEN`, `UCI`

---

## Cambio 2 — Cálculo de columnas derivadas de fechas (días entre eventos)

**Fecha:** 2026-06-06
**Archivo de entrada:** `producto1/14_MUNICIPIO_RES_COMPLETO.csv`
**Archivo de salida:** `producto1/14_MUNICIPIO_RES_COMPLETO_DIAS.csv`

### Aclaraciones previas

- **`FECHA_INGRESO` = "fecha de registro":** el dataset no contiene una columna `FECHA_REGISTRO`. `FECHA_INGRESO` (fecha de ingreso del paciente a la unidad de salud) es la columna que cumple esa función, por lo que se usa como equivalente de "fecha de registro" en la fórmula de "Días atención".
- **`EDAD` es la única columna numérica:** se revisaron muestras de las 41 columnas del dataset; todas las demás son categóricas (catálogos SI/NO/NO APLICA/SE IGNORA, nombres de entidades/municipios/países, clasificaciones, etc.). `EDAD` es la única que contiene valores estrictamente numéricos.

### Columnas nuevas y fórmulas

| Columna nueva | Fórmula (días = fecha_mayor − fecha_menor) | Qué mide |
|---|---|---|
| `Días sin atención` | `FECHA_INGRESO − FECHA_SINTOMAS` | Retraso entre el inicio de síntomas y el ingreso/registro del paciente en la unidad de salud |
| `Días contagio` | `FECHA_DEF − FECHA_SINTOMAS` | Duración de la enfermedad: días entre el inicio de síntomas y el fallecimiento |
| `Días atención` | `FECHA_DEF − FECHA_INGRESO` | Duración de la atención médica: días entre el ingreso a la unidad de salud y el fallecimiento |

### Manejo de valores faltantes en `FECHA_DEF`

Al inspeccionar `FECHA_DEF` se encontraron **dos formas distintas de valor faltante**:

| Valor encontrado | Filas | % | Significado |
|---|---|---|---|
| `"NA"` | 429,047 | 96.67% | Paciente no falleció |
| `""` (cadena vacía) | 5,058 | 1.14% | Dato faltante / sin capturar |
| Fecha válida (`YYYY-MM-DD`) | 9,732 | 2.19% | Paciente falleció, fecha registrada |

- `FECHA_INGRESO` y `FECHA_SINTOMAS` **no** presentan valores `"NA"` ni vacíos (100% fechas válidas), por lo que `Días sin atención` se calcula en el 100% de los registros.
- Para las filas donde `FECHA_DEF` es `"NA"` **o** está vacía (total: 434,105 filas, 97.81%), las columnas `Días contagio` y `Días atención` se rellenan con el valor **`null`**, ya que no es posible calcular una diferencia de fechas sin una fecha de defunción válida.

### Resultado esperado

| Métrica | Valor |
|---|---|
| Filas totales | 443,837 |
| Filas con `Días sin atención` calculado | 443,837 (100%) |
| Filas con `Días contagio` / `Días atención` calculados | 9,732 (2.19%) |
| Filas con `Días contagio` / `Días atención` = `null` | 434,105 (97.81%) |
| Columnas resultantes | 41 originales + 3 nuevas = 44 |

### Casos especiales detectados y cómo se manejaron

**1. Fechas que coinciden (mismo día) → resultado `0`, no `1`**

La resta se define como `fecha_mayor − fecha_menor` en días completos. Cuando ambas fechas son iguales, la diferencia matemática es `0` (no `1`), y así se dejó — es el resultado correcto y consistente con cómo `datetime` calcula diferencias de fechas en Python (`(fecha2 - fecha1).days`). No se aplicó ningún ajuste especial porque `0` representa fielmente "el evento ocurrió el mismo día".

| Columna | Filas con valor `0` (mismo día) |
|---|---|
| `Días sin atención` (ingreso = síntomas) | 54,343 |
| `Días contagio` (defunción = síntomas) | 98 |
| `Días atención` (defunción = ingreso) | 980 |

**2. Valores negativos → inconsistencias en los datos de origen, se dejaron tal cual**

Se encontraron **2 filas** donde la fecha de defunción (`FECHA_DEF`) es **anterior** a `FECHA_SINTOMAS` y/o `FECHA_INGRESO`, lo cual no debería ser posible (no se puede fallecer antes de enfermar o de ingresar a atención médica). Esto produce diferencias negativas:

| Fila (CSV) | FECHA_INGRESO | FECHA_SINTOMAS | FECHA_DEF | Días sin atención | Días contagio | Días atención |
|---|---|---|---|---|---|---|
| 3099 | 2020-05-05 | 2020-05-01 | 2020-05-01 | 4 | 0 | **-4** |
| 438451 | 2020-05-15 | 2020-05-15 | 2020-05-14 | 0 | **-1** | **-1** |

*Resumen:* `Días contagio` tiene 1 valor negativo (mín. `-1`); `Días atención` tiene 2 valores negativos (mín. `-4`).

**Cómo se manejaron y por qué:** se dejaron los valores negativos calculados tal como resultan de la resta, **sin corregirlos ni convertirlos a `null`**. Razón: son solo 2 filas de 443,837 (0.0005%), y representan **errores de captura en los datos originales** (la fecha de defunción quedó registrada antes que la de síntomas/ingreso), no errores en la fórmula ni en el script. Modificarlos silenciosamente ocultaría un problema real de calidad de datos; dejarlos visibles permite detectarlos y, si se desea, filtrarlos explícitamente en un análisis posterior. Se documentan aquí para que quede constancia de su existencia y origen.

**3. Rango general de los resultados (para referencia)**

| Columna | Mínimo | Máximo | Valores `null` |
|---|---|---|---|
| `Días sin atención` | 0 | 335 | 0 |
| `Días contagio` | -1 | 368 | 434,105 |
| `Días atención` | -4 | 365 | 434,105 |

---

## Cambio 3 — Totales de defunciones por año

**Fecha:** 2026-06-06
**Archivo analizado:** `producto1/14_MUNICIPIO_RES_COMPLETO_DIAS.csv`

### Filtro aplicado

Se cuenta como "defunción" toda fila donde `FECHA_DEF` contiene una **fecha válida** (formato `YYYY-MM-DD`), excluyendo los valores faltantes `"NA"` y `""` (cadena vacía) descritos en el Cambio 2. El año se obtiene tomando los primeros 4 caracteres de `FECHA_DEF`.

```python
if fecha_def not in ('NA', ''):
    anio = fecha_def[:4]
```

### Resultado

| Año | Defunciones | % del total de defunciones | % del dataset completo |
|---|---|---|---|
| 2020 | 3,202 | 32.90% | 0.7214% |
| 2021 | 4,518 | 46.42% | 1.0179% |
| 2022 | 1,085 | 11.15% | 0.2445% |
| 2023 | 406 | 4.17% | 0.0915% |
| 2024 | 268 | 2.75% | 0.0604% |
| 2025 | 221 | 2.27% | 0.0498% |
| 2026 | 32 | 0.33% | 0.0072% |
| **Total** | **9,732** | **100%** | **2.1928%** |

### Observaciones

- El total de defunciones (9,732) coincide exactamente con el número de filas para las que se pudieron calcular `Días contagio` y `Días atención` en el Cambio 2, lo cual confirma la consistencia del filtro aplicado en ambos pasos.
- **2021 concentra el mayor número de defunciones** (46.42%), seguido de 2020 (32.90%) — juntos representan ~79% del total, consistente con los picos de la pandemia de COVID-19 en México.
- A partir de 2022 las cifras descienden de forma sostenida cada año, reflejando la disminución de la mortalidad asociada conforme avanzó la pandemia.
- El año 2026 solo tiene 32 registros porque el dataset está cortado a la fecha de extracción (no es un año completo).

---

## Cambio 4 — Cálculo de la tasa de mortalidad 2020 (general, hombres, mujeres)

**Fecha:** 2026-06-06
**Script:** `producto1/calcular_tasa_mortalidad.py`
**Archivo analizado:** `producto1/14_MUNICIPIO_RES_COMPLETO_DIAS.csv`

### Verificación del dato de población (INEGI)

Fuente: https://www.inegi.org.mx/temas/estructura/ — Censo de Población y Vivienda 2020.

El dato nacional citado por el usuario (126,014,024 habitantes) **se confirma como correcto**
para México en 2020 (64,540,634 mujeres / 51.2% y 61,473,390 hombres / 48.8%). Sin embargo,
ese total **no corresponde al alcance geográfico real del dataset** `producto1`: el archivo
está delimitado por `ENTIDAD_UM = QUERÉTARO` (la entidad de la unidad médica que atendió al
paciente), concentrando 414,911 de 443,837 filas (93.5%) en Querétaro.

Por esta razón se usó, en su lugar, la población de **Querétaro 2020** que el usuario obtuvo
aplicando un filtro geográfico en la misma página del INEGI:

| | Total | Hombres | Mujeres |
|---|---|---|---|
| Población Querétaro 2020 (INEGI) | 2,368,467 | 1,156,820 | 1,211,647 |

Verificación de consistencia interna: 1,156,820 + 1,211,647 = 2,368,467 ✓ (la suma de hombres
y mujeres coincide exactamente con el total reportado, confirmando que el dato del filtro es
internamente consistente).

### Numerador: defunciones de 2020

**Filtro aplicado:** filas donde `FECHA_DEF` inicia con `"2020"` (fecha de defunción válida,
ver Cambio 3) **y** `ENTIDAD_RES = "QUERÉTARO"` (paciente residente de Querétaro).

**¿Por qué filtrar también por `ENTIDAD_RES` y no usar las 3,202 defunciones de 2020 ya
contadas en el Cambio 3?** El Cambio 3 cuenta defunciones de *todo el dataset* (delimitado por
`ENTIDAD_UM`, es decir "atendido en Querétaro" sin importar dónde reside el paciente). Para que
una tasa de mortalidad sea válida, el numerador (defunciones) y el denominador (población) deben
referirse **a la misma población**. La población del INEGI es población *residente*, así que el
numerador debe contar defunciones de **residentes** de Querétaro, no de personas atendidas ahí.
Al aplicar este filtro de consistencia, el conteo cambia de 3,202 a:

| | Total | Hombres | Mujeres |
|---|---|---|---|
| Defunciones 2020 (residentes de Querétaro) | 2,725 | 1,765 | 960 |

*(Para referencia: de las 3,202 defunciones de 2020 registradas en unidades médicas de
Querétaro — Cambio 3 —, 2,725 (85.1%) corresponden a personas que además residían en
Querétaro; las 477 restantes residían en otros estados y fueron trasladadas/atendidas ahí.)*

### Fórmula utilizada

Tasa bruta de mortalidad (estándar demográfico):

```
Tasa = (defunciones del periodo / población total del periodo) × 1,000
```

expresada como "defunciones por cada 1,000 habitantes". Se aplicó la misma fórmula de forma
separada para la población general, hombres y mujeres (cada grupo dividido entre su propia
población).

### Resultado

| Grupo | Defunciones 2020 | Población 2020 | Tasa de mortalidad (‰) |
|---|---|---|---|
| **General** | 2,725 | 2,368,467 | **1.1505** |
| **Hombres** | 1,765 | 1,156,820 | **1.5257** |
| **Mujeres** | 960 | 1,211,647 | **0.7923** |

### Observaciones

- La tasa de mortalidad de **hombres (1.53‰) es ~1.93 veces mayor** que la de **mujeres
  (0.79‰)**, consistente con la distribución de defunciones encontrada (1,765 hombres vs.
  960 mujeres) a pesar de que la población femenina de Querétaro es ligeramente mayor
  (1,211,647 vs. 1,156,820).
- **Importante — alcance de la tasa calculada:** esta tasa **no es la tasa de mortalidad
  general de Querétaro**, sino una tasa calculada a partir de un dataset de vigilancia
  epidemiológica de COVID-19/enfermedad respiratoria (columnas como `NEUMONIA`,
  `RESULTADO_PCR`, `CLASIFICACION_FINAL_COVID`, etc. — ver Cambio 1). Es decir, el numerador
  son defunciones registradas dentro de ese sistema de vigilancia (personas con sospecha o
  confirmación de enfermedad respiratoria/COVID que fueron atendidas médicamente), no el
  total de defunciones por todas las causas de la población de Querétaro en 2020. Para
  obtener la "tasa de mortalidad general" en sentido estricto se requeriría el total de
  defunciones por todas las causas (p. ej. estadísticas de mortalidad del INEGI/SSA), no
  solo las capturadas por este sistema de vigilancia.
- Con esa salvedad, los valores reportados arriba son la mejor estimación posible **con los
  datos disponibles en este proyecto** (`producto1`) y la población verificada de Querétaro
  2020 del INEGI.

---

*Los cambios futuros se registrarán a continuación de este documento.*
