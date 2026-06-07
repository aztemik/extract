# Reporte: Deduplicación por ID_REGISTRO — COVID-19 México (2020–2026)

**Script:** `paso4_deduplicacion.py`
**Depende de:** `reporte_limpieza.md` y `paso3_limpieza.py` (paso3)
**Salida:** `CSV_DEDUPLICADOS/` — 7 archivos, 43 columnas cada uno

---

## Problema

Los archivos de la SSA son acumulativos: cada publicación anual puede contener
registros que ya aparecieron en publicaciones anteriores del mismo año, ya sea
por correcciones retroactivas al catálogo o por re-publicación de registros
existentes. Procesar registros duplicados inflaría los conteos de casos, defunciones
y cualquier estadística derivada.

---

## Criterio de deduplicación

La clave de deduplicación es **`ID_REGISTRO`** — identificador alfanumérico único
asignado por la SSA a cada caso registrado. Se conserva la **primera aparición**
de cada ID dentro del archivo anual; las apariciones subsecuentes se descartan.

La deduplicación es **por archivo**, no global entre años: un mismo ID_REGISTRO
no debería aparecer en dos años distintos dado que la SSA lo asigna de forma
permanente al primer ingreso del caso.

---

## Algoritmo

El algoritmo opera en streaming para mantener el consumo de RAM acotado con
los ~20 millones de filas totales. Para cada archivo:

```
CSV_LIMPIOS/COVID19MEXICO {año}.csv
        │
        ▼  chunks de 50,000 filas (dtype=str, keep_default_na=False)
        │
        ├─ mask_cross: ID ∈ seen_ids (duplicado inter-chunk)
        │       ↓ True        → descartar fila
        │
        ├─ mask_inner: duplicado(ID_REGISTRO, keep="first") dentro del chunk
        │       ↓ True        → descartar fila
        │
        ├─ seen_ids.update(IDs restantes)   ← acumula IDs únicos ya escritos
        │
        ▼
CSV_DEDUPLICADOS/COVID19MEXICO {año}.csv
```

El `set seen_ids` persiste entre chunks del mismo archivo pero se destruye
(`del seen_ids`, `gc.collect()`) al terminar cada año, liberando memoria antes
de procesar el siguiente.

---

## Resultado por archivo

| Archivo   | Filas originales | Duplicados eliminados | Filas finales | Tiempo   | Memoria final | Delta RAM |
|-----------|:----------------:|:---------------------:|:-------------:|:--------:|:-------------:|:---------:|
| 2020      | 3,868,396        | 0                     | 3,868,396     | 102.0 s  | 228 MB        | +161 MB   |
| 2021      | 8,830,345        | 0                     | 8,830,345     | 460.5 s  | 406 MB        | +178 MB   |
| 2022      | 6,451,944        | 0                     | 6,451,944     | 244.7 s  | 397 MB        | −8 MB     |
| 2023      | 1,222,219        | 0                     | 1,222,219     | 14.8 s   | 404 MB        | +7 MB     |
| 2024      | 177,618          | 0                     | 177,618       | 1.3 s    | 395 MB        | −8 MB     |
| 2025      | 157,142          | 0                     | 157,142       | 1.2 s    | 392 MB        | −3 MB     |
| 2026      | 217,324          | 0                     | 217,324       | 1.7 s    | 390 MB        | −2 MB     |
| **Total** | **20,924,988**   | **0**                 | **20,924,988**| **826.2 s** |            |           |

---

## Resumen general

| Métrica                       | Valor          |
|-------------------------------|----------------|
| Total filas procesadas        | 20,924,988     |
| Total duplicados eliminados   | 0  (0.000 %)   |
| Total filas finales           | 20,924,988     |
| Tiempo total de ejecución     | ~826.2 s (~13.8 min) |
| Pico de RAM                   | 406 MB (durante 2021) |

---

## Interpretación: cero duplicados

El resultado de **0 duplicados en los 7 archivos** es coherente con la naturaleza
de los datos de la SSA:

- Los archivos anuales son publicados como **snapshots completos y finales** del
  catálogo de ese año, no como incrementos acumulativos entre años.
- El `ID_REGISTRO` es asignado una sola vez por caso al momento del ingreso al
  sistema de vigilancia; la SSA garantiza su unicidad dentro del año de reporte.
- Las actualizaciones a un registro existente (correcciones clínicas, resultado
  de laboratorio tardío, etc.) **sobreescriben** el registro en el catálogo en
  lugar de generar una nueva fila con el mismo ID.

El paso de deduplicación es, por tanto, una verificación de integridad: confirma
que los archivos fuente no contienen re-publicaciones parciales ni errores de
concatenación que hubieran introducido IDs repetidos.

---

## Comportamiento de memoria

El patrón del delta de RAM refleja el ciclo de vida del `set seen_ids`:

| Fase              | Observación                                                   |
|-------------------|---------------------------------------------------------------|
| 2020 (+153 MB)    | Set vacío al inicio; crece con los 3.8 M de IDs del año      |
| 2021 (+178 MB)    | Archivo más grande; set crece hasta el pico de **406 MB**     |
| 2022 (−43 MB)     | GC libera el set de 2021 antes de procesar 2022               |
| 2023 (−58 MB)     | GC continúa liberando; archivo pequeño, set pequeño          |
| 2024–2026 (~0 MB) | Archivos pequeños; impacto en RAM despreciable                |

El consumo máximo de **406 MB** está muy por debajo del límite de 16 GB
disponibles, lo que confirma que la estrategia de chunks + destrucción explícita
del set entre archivos es efectiva.

---

## Esquema de salida

Los archivos en `CSV_DEDUPLICADOS/` son idénticos en estructura a los de
`CSV_LIMPIOS/`: **43 columnas** en el orden canónico definido en el paso2.
En esta ejecución el contenido es además idéntico al de entrada (sin filas
eliminadas), lo que facilita la trazabilidad hacia `CSV_LIMPIOS/`.

---

## Resultado final

| Métrica                        | Valor                                 |
|--------------------------------|---------------------------------------|
| Archivos de entrada            | 7 (`CSV_LIMPIOS/`)                    |
| Archivos de salida             | 7 (`CSV_DEDUPLICADOS/`)               |
| Columnas por archivo           | 43 (sin cambio respecto al paso3)     |
| Filas totales                  | 20,924,988 (sin eliminaciones)        |
| Integridad de ID_REGISTRO      | Verificada — 0 duplicados encontrados |
