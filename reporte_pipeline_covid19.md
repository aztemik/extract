# Reporte: Pipeline de Procesamiento — COVID-19 México (Entidad 22, Querétaro)

## Objetivo

Obtener un dataset limpio, unificado y sin duplicados de **438,357 registros** de COVID-19 correspondientes a la entidad 22 (Querétaro), a partir de 7 archivos CSV anuales publicados por la SSA (2020–2026), totalizando **20,924,988 registros nacionales**.

## Problema inicial

El enfoque anterior (concatenar los 7 archivos primero y luego procesar) saturaba la memoria de la laptop (16GB RAM, Ryzen 7 7000), provocando cuelgues y pérdida de datos — se obtenían ~200,000 registros en lugar de los 438,357 esperados.

## Solución aplicada

Se invirtió el flujo: procesar cada archivo de forma individual y concatenar al final, usando lectura por chunks de 50,000 filas para controlar el consumo de memoria (~81 MB estables).

## Fases ejecutadas

### Fase 0 — Análisis de encabezados

Se leyeron solo los headers de los 7 archivos para comparar columnas. Se detectó que los archivos 2020–2023 usaban `RESULTADO_LAB` y `CLASIFICACION_FINAL`, mientras que 2024–2026 las reemplazaron por `RESULTADO_PCR`, `RESULTADO_PCR_COINFECCION`, `CLASIFICACION_FINAL_COVID` y `CLASIFICACION_FINAL_FLU` (ampliación de vigilancia a influenza).

**Script:** `general/paso1_analisis_encabezados.py` → **Salida:** `general/reporte_encabezados.csv`, `general/reporte_analisis_encabezados.md`

### Fase 0.5 — Normalización de columnas

Se unificaron los 7 archivos al esquema nuevo (42 columnas). En los archivos 2020–2023 se renombraron las columnas equivalentes y se crearon las faltantes con valor "NA".

**Script:** `general/paso2_normalizar_archivos.py` → **Salida:** `CSV_NORMALIZADOS/` (7 archivos, 42 columnas cada uno), `general/reporte_normalizar_archivos.md`

### Fase 1 — Limpieza

Se reemplazó el valor "9999-99-99" en la columna `FECHA_DEF` por "NA". Este valor no es dato sucio, sino la convención de la SSA para indicar que el paciente no falleció (97.78% de los registros).

**Script:** `general/paso3_limpieza.py` → **Salida:** `CSV_LIMPIOS/` (7 archivos)

### Fase 2 — Deduplicación por archivo

Se eliminaron duplicados basándose en `ID_REGISTRO` dentro de cada archivo. Resultado: 0 duplicados encontrados, lo cual es esperado porque cada snapshot anual tiene IDs únicos.

**Script:** `general/paso4_deduplicacion.py` → **Salida:** `CSV_DEDUPLICADOS/` (7 archivos)

### Fase 3 — Filtrado por entidad

Se conservaron solo los registros donde `ENTIDAD_NAC = 22` o `ENTIDAD_RES = 22` (o ambas). De 20,924,988 registros nacionales quedaron 444,278 (2.12%).

**Script:** `nac_res_22/paso1_filtrado.py` → **Salida:** `CSV_FILTRADOS/` (7 archivos)

### Fase 4 — Concatenación y deduplicación global

Se concatenaron los 7 archivos filtrados y se realizó una deduplicación global por `ID_REGISTRO` para eliminar pacientes que aparecían en más de un año. Se encontraron 5,921 duplicados cross-año (todos provenientes de 2026, casos en seguimiento activo re-publicados).

**Script:** `nac_res_22/paso2_concatenacion.py` → **Salida:** `CSV_FINAL/COVID19MEXICO_FINAL.csv`

## Resultado final

| Métrica | Valor |
|---|---|
| Archivos fuente | 7 (2020–2026) |
| Registros nacionales totales | 20,924,988 |
| Registros tras filtro entidad 22 | 444,278 |
| Duplicados cross-año eliminados | 5,921 |
| **Registros finales** | **438,357** |

## Estructura de carpetas generada

```
garita/
├── CSV_ORIGINALES/         ← Archivos originales (no modificados)
├── CSV_NORMALIZADOS/       ← 42 columnas unificadas
├── CSV_LIMPIOS/            ← FECHA_DEF corregida
├── CSV_DEDUPLICADOS/       ← Sin duplicados internos
├── CSV_FILTRADOS/          ← Solo entidad 22
├── CSV_FINAL/              ← Archivo final concatenado
├── general/                ← Preprocesamiento general (pasos 1–4)
│   ├── paso1_analisis_encabezados.py
│   ├── paso2_normalizar_archivos.py
│   ├── paso3_limpieza.py
│   ├── paso4_deduplicacion.py
│   ├── reporte_encabezados.csv
│   ├── reporte_analisis_encabezados.md
│   └── reporte_normalizar_archivos.md
└── nac_res_22/             ← Filtrado y consolidación entidad 22 (pasos 1–2)
    ├── paso1_filtrado.py
    └── paso2_concatenacion.py
```
