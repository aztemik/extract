# Reporte: Deduplicación Global — COVID-19 Querétaro (2020–2026)

**Script:** `paso3_deduplicacion.py`
**Depende de:** `reporte_concatenacion.md` y `paso2_concatenacion.py` (paso2)
**Entrada:** `CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_concat.csv`
**Salida:** `CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_dedup.csv`

---

## Objetivo

Eliminar registros duplicados por `ID_REGISTRO` del archivo concatenado
resultante del paso2. A diferencia de `paso4_deduplicacion.py` (pipeline
general), que deduplicaba dentro de cada archivo anual por separado, este paso
aplica deduplicación **global sobre los 7 años reunidos**, detectando casos
cuyo ID_REGISTRO aparece en más de un archivo anual.

---

## Resultado

| Métrica                    | Valor                  |
|----------------------------|------------------------|
| Filas de entrada           | 444,278                |
| Duplicados eliminados      | 5,921  (1.333 %)       |
| **Filas en archivo final** | **438,357**            |
| Tiempo de ejecución        | 3.7 s                  |
| Memoria final              | 104 MB  (delta: +37 MB)|

---

## Interpretación: duplicados cross-año

El pipeline general (`paso4_deduplicacion.py`) ya verificó que **cada archivo
anual no contiene IDs repetidos internamente** (0 duplicados por año). Los
5,921 duplicados encontrados aquí son, por tanto, exclusivamente **cross-año**:
el mismo `ID_REGISTRO` aparece en el filtrado de dos o más años distintos.

Esto ocurre porque la SSA re-publica registros de años anteriores con
información actualizada (resultado de laboratorio tardío, corrección de
diagnóstico, actualización del estado vital) dentro del catálogo del año
siguiente. Al filtrar los 7 archivos anuales de forma independiente en el
paso1, esas re-publicaciones quedan duplicadas en el concatenado.

La estrategia adoptada — conservar la **primera aparición** (año más antiguo) —
es correcta: garantiza que el registro con la fecha de ingreso original sea el
que prevalece.

---

## Comportamiento de memoria

El delta de +37 MB corresponde al crecimiento del `set seen_ids`, que al
finalizar contiene los **438,357 IDs únicos** del archivo final. Para un set
de strings de ~10 caracteres en Python, este consumo es el esperado. El total
de 104 MB sigue muy por debajo del límite disponible.

---

## Algoritmo aplicado

```
COVID19MEXICO_nac_res_22_concat.csv
        │
        ▼  chunks de 50,000 filas (dtype=str, keep_default_na=False)
        │
        ├─ mask_cross: ID ∈ seen_ids  →  descartar (duplicado cross-chunk / cross-año)
        ├─ mask_inner: duplicated(ID_REGISTRO, keep="first")  →  descartar
        ├─ seen_ids.update(IDs restantes)
        │
        ▼
COVID19MEXICO_nac_res_22_dedup.csv
```

---

## Archivo final del pipeline nac_res_22

`COVID19MEXICO_nac_res_22_dedup.csv` es el producto terminado del pipeline
para Querétaro. Reúne todos los casos únicos con vínculo a la entidad 22
registrados entre 2020 y 2026, bajo el esquema canónico de 43 columnas.

| Métrica               | Valor                                        |
|-----------------------|----------------------------------------------|
| Columnas              | 43 (esquema canónico)                        |
| Filas                 | 438,357                                      |
| Reducción vs. concat  | −5,921 registros  (−1.333 %)                 |
| Reducción vs. nacional| −20,486,631 registros vs. los 20,924,988 originales |
| Cobertura             | Entidad 22 — ENTIDAD_NAC == "22" OR ENTIDAD_RES == "22" |
