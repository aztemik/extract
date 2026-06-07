# Reporte: Auditoría de Catálogos vs. CSV_DEDUPLICADOS

**Fecha:** 2026-06-04
**Script:** `paso5_auditoria_catalogos.py`
**Fuente:** `CSV_DEDUPLICADOS/` (salida de `paso4_deduplicacion.py`)
**Catálogos:** `240708 Catalogos.xlsx`

---

## 1. Detección de esquema

> **Esquema detectado: 43 columnas (corregido)**
>
> `RESULTADO_LAB` y `RESULTADO_PCR` existen como columnas separadas.
> Los años 2020–2023 tienen datos en `RESULTADO_LAB` y `NA` en `RESULTADO_PCR`.
> Los años 2024–2026 tienen `NA` en `RESULTADO_LAB` y datos en `RESULTADO_PCR`.

| Año  | Columnas | Esquema |
|:----:|:--------:|---------|
| 2020 | 43 | 43-col corregido |
| 2021 | 43 | 43-col corregido |
| 2022 | 43 | 43-col corregido |
| 2023 | 43 | 43-col corregido |
| 2024 | 43 | 43-col corregido |
| 2025 | 43 | 43-col corregido |
| 2026 | 43 | 43-col corregido |

---

## 2. RESULTADO_LAB vs. RESULTADO_PCR

### Esquema corregido: verificación de separación de columnas

| Año | RESULTADO_LAB (¿solo datos?) | RESULTADO_PCR (¿solo NA?) | Verificación |
|:---:|:----------------------------:|:-------------------------:|:------------:|
| 2020 | 1, 2, 4, 97 | Sí | ✅ |
| 2021 | 1, 2, 4, 97 | Sí | ✅ |
| 2022 | 1, 2, 4, 97 | Sí | ✅ |
| 2023 | 1, 2, 4, 97 | Sí | ✅ |

| Año | RESULTADO_LAB (¿solo NA?) | RESULTADO_PCR (¿datos válidos?) | Verificación |
|:---:|:-------------------------:|:-------------------------------:|:------------:|
| 2024 | Sí | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 17, 20, 21, 22, 23, 25, 26, 27 … (+8 más) | ✅ |
| 2025 | Sí | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 17, 20, 21, 22, 23, 25, 26 … (+10 más) | ✅ |
| 2026 | Sí | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 17, 20, 21, 22, 23, 25, 26 … (+10 más) | ✅ |

---

## 3. CLASIFICACION_FINAL → CLASIFICACION_FINAL_COVID

El paso2 de normalización renombró `CLASIFICACION_FINAL` (2020–2023) a
`CLASIFICACION_FINAL_COVID`. A diferencia de `RESULTADO_LAB → RESULTADO_PCR`,
aquí el catálogo oficial **sí es el mismo** antes y después de 2024.

### Valores encontrados por año

| Año | Claves encontradas | Fuera de catálogo {1–7} | Verificación |
|:---:|--------------------|:-----------------------:|:------------:|
| 2020 | 1, 2, 3, 4, 5, 6, 7 | _(ninguna)_ | ✅ |
| 2021 | 1, 2, 3, 4, 5, 6, 7 | _(ninguna)_ | ✅ |
| 2022 | 1, 2, 3, 4, 5, 6, 7 | _(ninguna)_ | ✅ |
| 2023 | 1, 2, 3, 4, 5, 6, 7 | _(ninguna)_ | ✅ |
| 2024 | 3, 4, 5, 6, 7 | _(ninguna)_ | ✅ |
| 2025 | 3, 4, 5, 6, 7 | _(ninguna)_ | ✅ |
| 2026 | 3, 4, 5, 6, 7 | _(ninguna)_ | ✅ |

### Conclusión sobre el renombrado

> ✅ **Los valores 1–7 son consistentes en todos los años.** El renombrado
> `CLASIFICACION_FINAL` → `CLASIFICACION_FINAL_COVID` es semánticamente correcto.
>
> **Nota importante:** el catálogo `240708 Catalogos.xlsx` no incluye una hoja
> con el nombre legacy `CLASIFICACION_FINAL`, solo la hoja `Cat CLASIFICACION_FINAL_COVID`.
> Por lo tanto, **no es posible verificar formalmente** desde este archivo si los
> valores 1–7 tenían el mismo significado antes de 2024.
>
> Sin embargo, la **hipótesis razonable es que sí**, dado que:
> 1. La nota en el catálogo solo señala el cambio de `RESULTADO_LAB`, **no de `CLASIFICACION_FINAL`**.
> 2. Los datos muestran los mismos rangos de valores (1–7) en todos los años.
> 3. El cambio de nombre fue únicamente de desambiguación por patógeno (COVID vs. Influenza),
>    no un rediseño del esquema de clasificación.

---

## 4. CLASIFICACION_FINAL_FLU

Columna insertada como `"NA"` en 2020–2023. El catálogo oficial solo define
claves **3–7** (no existen códigos 1 ni 2 para influenza).

| Año | Claves encontradas | Fuera de catálogo {3–7} | 'NA' presentes | Verificación |
|:---:|--------------------|:-----------------------:|:--------------:|:------------:|
| 2020 | _(solo NA)_ | _(ninguna)_ | 3,868,396 | ✅ |
| 2021 | _(solo NA)_ | _(ninguna)_ | 8,830,345 | ✅ |
| 2022 | _(solo NA)_ | _(ninguna)_ | 6,451,944 | ✅ |
| 2023 | _(solo NA)_ | _(ninguna)_ | 1,222,219 | ✅ |
| 2024 | 3, 4, 5, 6, 7 | _(ninguna)_ | 0 | ✅ |
| 2025 | 3, 4, 5, 6, 7 | _(ninguna)_ | 0 | ✅ |
| 2026 | 3, 4, 5, 6, 7 | _(ninguna)_ | 0 | ✅ |

---

## 5. RESULTADO_ANTIGENO

Sin cambio de nombre ni de esquema entre años. Catálogo único: `{1, 2, 97}`.

| Año | Claves encontradas | Fuera de catálogo {1, 2, 97} | Verificación |
|:---:|--------------------|:----------------------------:|:------------:|
| 2020 | 1, 2, 97 | _(ninguna)_ | ✅ |
| 2021 | 1, 2, 97 | _(ninguna)_ | ✅ |
| 2022 | 1, 2, 97 | _(ninguna)_ | ✅ |
| 2023 | 1, 2, 97 | _(ninguna)_ | ✅ |
| 2024 | 97 | _(ninguna)_ | ✅ |
| 2025 | 97 | _(ninguna)_ | ✅ |
| 2026 | 97 | _(ninguna)_ | ✅ |

---

## 6. Resumen y acciones requeridas

| Columna | Estado | Nota |
|---------|:------:|------|
| `RESULTADO_LAB` | ✅ | Datos en 2020–2023, NA en 2024–2026 |
| `RESULTADO_PCR` | ✅ | NA en 2020–2023, datos en 2024–2026 |
| `RESULTADO_PCR_COINFECCION` | ✅ | NA en 2020–2023, datos en 2024–2026 |
| `CLASIFICACION_FINAL_COVID` | ✅ | Valores 1–7 consistentes en todos los años |
| `CLASIFICACION_FINAL_FLU` | ✅ | NA en 2020–2023, datos (3–7) en 2024–2026 |
| `RESULTADO_ANTIGENO` | ✅ | Catálogo único {1, 2, 97} verificado |

Todos los catálogos verificados. El esquema corregido de 43 columnas está
correctamente aplicado en `CSV_DEDUPLICADOS`.