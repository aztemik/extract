# Reporte: Concatenación Final — Entidad 22 (Querétaro) COVID-19 México (2020–2026)

**Scripts:** `paso1_concatenacion.py` → `paso2_analisis_duplicados.py`
**Salida:** `FINAL_CSV/COVID19MEXICO_entidad22_final.csv`

---

## 1. Objetivo

Unir los dos pipelines de filtrado de la entidad 22 en un único CSV definitivo:

| Pipeline | Criterio | Registros |
|----------|----------|----------:|
| NAC/RES | `ENTIDAD_NAC == "22"` OR `ENTIDAD_RES == "22"` | 438,357 |
| UM==22 | `ENTIDAD_UM == "22"` AND `ENTIDAD_NAC != "22"` AND `ENTIDAD_RES != "22"` | 5,480 |
| **Total** | | **443,837** |

---

## 2. Por qué no hay duplicados por diseño

El criterio de UM==22 **exige** que el paciente no haya nacido ni resida en Querétaro (`ENTIDAD_NAC != "22"` AND `ENTIDAD_RES != "22"`). Cualquier registro que cumpla esa condición queda excluido del filtro NAC/RES por definición. Los dos conjuntos son **disjuntos**: no existe ningún `ID_REGISTRO` que pueda aparecer en ambos archivos fuente.

---

## 3. Paso 1 — Concatenación

**Script:** `paso1_concatenacion.py`

| Métrica | Valor |
|---------|------:|
| Fuente 1 | `COVID19MEXICO_nac_res_22_dedup.csv` |
| Fuente 2 | `COVID19MEXICO_um22_dedup.csv` |
| Filas NAC/RES | 438,357 |
| Filas UM==22 | 5,480 |
| **Total filas concatenadas** | **443,837** |
| Tiempo de ejecución | 3.2 s |
| RAM delta | +5 MB |
| Archivo generado | `COVID19MEXICO_entidad22_final.csv` |

---

## 4. Paso 2 — Análisis de duplicados

**Script:** `paso2_analisis_duplicados.py`

| Métrica | Valor |
|---------|------:|
| Total filas analizadas | 443,837 |
| Duplicados encontrados | **0  (0.0000 %)** |
| Filas únicas | 443,837 |
| Tiempo de ejecución | 1.5 s |
| RAM final | 96 MB  (delta: +29 MB) |

El delta de +29 MB corresponde al crecimiento del `set seen_ids`, que al finalizar contiene los 443,837 `ID_REGISTRO` únicos del archivo. Para un set de strings de ~10 caracteres en Python, ese consumo es el esperado.

**Resultado:** `INTEGRIDAD OK — sin duplicados, la unión es disjunta por diseño.`

---

## 5. Archivo final

| Métrica | Valor |
|---------|-------|
| Nombre | `COVID19MEXICO_entidad22_final.csv` |
| Columnas | 43 (esquema canónico) |
| Filas | 443,837 |
| Cobertura | Entidad 22 (Querétaro) — todos los vínculos posibles |
| Período | 2020 – 2026 |

### Composición del archivo

```
COVID19MEXICO_nac_res_22_dedup.csv   438,357  (98.77%)  ← NAC o RES en Qro.
COVID19MEXICO_um22_dedup.csv           5,480   (1.23%)  ← Foráneos atendidos en Qro.
─────────────────────────────────────────────
COVID19MEXICO_entidad22_final.csv    443,837  (100.00%)
```

---

## 6. Árbol de archivos en `FINAL_CSV/`

```
FINAL_CSV/
  ├── paso1_concatenacion.py           ← concatena los dos pipelines
  ├── paso2_analisis_duplicados.py     ← verifica integridad del resultado
  ├── COVID19MEXICO_entidad22_final.csv  ← archivo final (443,837 filas · 43 cols)
  └── reporte_concatenacion_final.md   ← este documento
```
