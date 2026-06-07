# Reporte: Limpieza de FECHA_DEF — COVID-19 México (2020–2026)

**Script:** `paso3_limpieza.py`
**Depende de:** `reporte_normalizar_archivos.md y  paso2_normalizar_archivos.py` (paso2)
**Salida:** `CSV_LIMPIOS/` — 7 archivos, 43 columnas cada uno

---

## Problema

Los archivos normalizados en el paso anterior contienen en la columna `FECHA_DEF`
valores centinela como `"9999-99-99"` que la SSA usa para indicar que el paciente
**no falleció** (ausencia de fecha de defunción). Este valor no es una fecha real
y si se procesa sin limpiar puede:

- Producir fechas fuera de rango al parsear con `pd.to_datetime()`
- Distorsionar estadísticas de mortalidad (máximos, distribuciones temporales)
- Generar errores en joins o filtros por rango de fechas

---

## Causa del valor centinela

La SSA codifica la ausencia de defunción con una fecha compuesta solo de `9`s y
guiones (`9999-99-99`), convención heredada de sistemas de registro de salud
pública donde un campo de fecha no puede quedar vacío. No existe un estándar
uniforme: algunos registros pueden usar variantes como `99-99-9999` o `9-9-99`.

---

## Solución aplicada

Se reemplaza cualquier valor de `FECHA_DEF` que esté compuesto **únicamente de
dígitos `9` y guiones** por la cadena `"NA"`, alineando su representación con
el convenio ya establecido en el paso2 para columnas estructuralmente ausentes.

### Expresión regular utilizada

```python
FECHA_NINES_RE = r"^[9-]+$"
```

La regex es deliberadamente permisiva: cubre `9999-99-99`, `99-99-9999`,
`999999` y cualquier otra variante que la SSA pueda haber usado en distintos
años, sin asumir un formato fijo.

### Flujo por archivo

```
CSV_NORMALIZADOS/COVID19MEXICO {año}.csv
        │
        ▼  chunks de 50,000 filas (dtype=str, keep_default_na=False)
        │
        ├─ strip() + match FECHA_NINES_RE
        │       ↓ True           ↓ False
        │   → "NA"          → sin cambio
        │
        ▼
CSV_LIMPIOS/COVID19MEXICO {año}.csv
```

### Parámetros de lectura relevantes

| Parámetro          | Valor   | Motivo                                                         |
|--------------------|---------|----------------------------------------------------------------|
| `dtype=str`        | str     | Evita que pandas interprete fechas o convierta NaN automático  |
| `keep_default_na`  | False   | Impide que cadenas como `"NA"` ya presentes se lean como `NaN` |
| `chunksize`        | 50,000  | Mantiene el consumo de RAM estable (~81 MB, igual que paso2)   |

---

## Alcance de la limpieza

Solo se interviene la columna `FECHA_DEF`. El resto de las 43 columnas se
escribe sin modificación. El script **no elimina filas**: un registro con
`FECHA_DEF = "NA"` representa a un paciente vivo o con defunción no registrada,
y debe conservarse para el análisis epidemiológico.

---

## Métricas de ejecución

El script imprime por archivo y al final un resumen acumulado:

| Métrica                          | Descripción                                      |
|----------------------------------|--------------------------------------------------|
| Filas totales                    | Contadas antes de iniciar (vía `count_lines`)    |
| Valores reemplazados             | Suma de celdas `FECHA_DEF` que hicieron match    |
| Porcentaje FECHA_DEF → NA        | `reemplazos / total_filas × 100`                 |
| Tiempo por archivo               | Segundos de procesamiento (wall time)            |
| Memoria antes / delta            | RSS del proceso en MB antes y variación al final |

La barra de progreso se actualiza en tiempo real con `\r` para no saturar la
terminal en archivos de millones de filas.

---

## Esquema de salida

Los archivos en `CSV_LIMPIOS/` son idénticos en estructura a los de
`CSV_NORMALIZADOS/`: **43 columnas** en el orden canónico definido en el paso2.
La única diferencia es el contenido de `FECHA_DEF`:

| Valor en CSV_NORMALIZADOS | Valor en CSV_LIMPIOS | Significado                    |
|---------------------------|----------------------|--------------------------------|
| `9999-99-99` (u otras variantes de 9s) | `NA` | Paciente sin defunción registrada |
| `2020-04-15` (fecha real) | `2020-04-15`         | Sin cambio                     |
| `""` (vacío)              | `""`                 | Sin cambio                     |

---

## Resultado de ejecución

| Año  | Filas totales | FECHA_DEF → NA | % reemplazado |
|:----:|-------------:|---------------:|:-------------:|
| 2020 | 3,868,396    | 3,657,126      | 94.54%        |
| 2021 | 8,830,345    | 8,648,559      | 97.94%        |
| 2022 | 6,451,944    | 6,409,913      | 99.35%        |
| 2023 | 1,222,219    | 1,212,116      | 99.17%        |
| 2024 | 177,618      | 171,447        | 96.53%        |
| 2025 | 157,142      | 151,543        | 96.44%        |
| 2026 | 217,324      | 209,280        | 96.30%        |
| **Total** | **20,924,988** | **20,459,984** | **97.78%** |

| Métrica                        | Valor                              |
|--------------------------------|------------------------------------|
| Archivos de entrada            | 7 (`CSV_NORMALIZADOS/`)            |
| Archivos de salida             | 7 (`CSV_LIMPIOS/`)                 |
| Columnas por archivo           | 43 (sin cambio respecto al paso2)  |
| Filas totales                  | 20,924,988 (sin eliminaciones)     |
| Columnas modificadas           | Solo `FECHA_DEF`                   |
| Tipo de modificación           | Reemplazo centinela → `"NA"`       |
