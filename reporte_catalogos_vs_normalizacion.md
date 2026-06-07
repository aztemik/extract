# Reporte: Catálogos SSA vs. Decisiones de Normalización

**Fecha:** 2026-06-04
**Fuentes comparadas:**
- `240708 Catalogos.xlsx` — catálogos oficiales SSA (corte 2024-07-08)
- `general/reporte_normalizar_archivos.md` — decisiones del paso 2 del pipeline

---

## Resumen ejecutivo

La normalización estructural (renombrado de columnas y esquema canónico) es **correcta**. Sin embargo, existe un **problema crítico semántico**: la columna `RESULTADO_PCR` contiene dos poblaciones de datos con catálogos de valores completamente diferentes según el año del archivo. Si el siguiente paso (reemplazo de claves numéricas por texto) aplica un único catálogo a toda la columna, producirá traducciones incorrectas para los años 2020–2023.

---

## 1. RESULTADO_LAB → RESULTADO_PCR

### Lo que dice el catálogo

La hoja **"Catálogo RESULTADO_LAB"** contiene la advertencia oficial:

> _"Esta variable dejó de ser incluida en el corte de base del día 2024-07-08, fue reemplazada por las variables RESULTADO_PCR Y RESULTADO_PCR_COINFECCION."_

Catálogo de **RESULTADO_LAB** (válido para archivos 2020–2023):

| Clave | Descripción |
|------:|-------------|
| 1 | POSITIVO A SARS-COV-2 |
| 2 | NO POSITIVO A SARS-COV-2 |
| 3 | RESULTADO PENDIENTE |
| 4 | RESULTADO NO ADECUADO |
| 97 | NO APLICA (CASO SIN MUESTRA) |

Catálogo de **RESULTADO_PCR** (válido para archivos 2024–2026):

| Clave | Descripción |
|------:|-------------|
| 1 | INFLUENZA AH1N1 PMD |
| 2 | INFLUENZA A H1 |
| 3 | INFLUENZA A H3 |
| 4 | INFLUENZA B |
| 5 | NEGATIVO |
| 6 | MUESTRA NO ADECUADA |
| 7 | ADENOVIRUS |
| … | (35 claves en total, hasta 999) |
| 34 | SARS-CoV-2 |
| 997 | NO APLICA (CASO SIN MUESTRA) |
| 998 | SIN COINFECCIÓN |
| 999 | PENDIENTE |

### Lo que hizo el pipeline

El paso 2 renombró `RESULTADO_LAB` → `RESULTADO_PCR` en los archivos 2020–2023, y mantuvo `RESULTADO_PCR` sin cambios en los archivos 2024–2026. Todos los registros quedaron en la misma columna.

### Problema detectado ⚠️

Los valores numéricos de 2020–2023 y 2024–2026 **comparten claves pero tienen significados distintos**:

| Clave | Significa en 2020–2023 (RESULTADO_LAB) | Significa en 2024–2026 (RESULTADO_PCR) |
|------:|----------------------------------------|-----------------------------------------|
| 1 | POSITIVO A SARS-COV-2 | INFLUENZA AH1N1 PMD |
| 2 | NO POSITIVO A SARS-COV-2 | INFLUENZA A H1 |
| 3 | RESULTADO PENDIENTE | INFLUENZA A H3 |
| 4 | RESULTADO NO ADECUADO | INFLUENZA B |
| 97 | NO APLICA (CASO SIN MUESTRA) | _(no existe en RESULTADO_PCR)_ |

Aplicar el catálogo `RESULTADO_PCR` a toda la columna decodificaría un "1" de 2020 como "INFLUENZA AH1N1 PMD" cuando realmente es "POSITIVO A SARS-COV-2". **Es un error silencioso que no rompe el script pero produce datos incorrectos.**

### Solución requerida para el siguiente paso

El reemplazo de valores debe ser **condicional por año** (o por archivo de origen):

- Filas de archivos 2020–2023 → usar catálogo **RESULTADO_LAB**
- Filas de archivos 2024–2026 → usar catálogo **RESULTADO_PCR**

Opciones de implementación:
1. Añadir una columna auxiliar `ANIO_ARCHIVO` al dataset final y aplicar un `map` condicional.
2. Procesar el reemplazo archivo por archivo antes de concatenar (más limpio).
3. Crear un catálogo unificado con claves compuestas `(anio, clave)`.

---

## 2. RESULTADO_PCR_COINFECCION

### Lo que dice el catálogo

No existe una hoja dedicada. Los 35 códigos de la hoja **"Catálogo RESULTADO_PCR"** aplican tanto a `RESULTADO_PCR` como a `RESULTADO_PCR_COINFECCION`. El código `998 = SIN COINFECCIÓN` es el centinela que indica ausencia de coinfección (y es el valor más frecuente en esta columna).

### Lo que hizo el pipeline

La columna fue insertada con valor `"NA"` para todos los registros 2020–2023 (la columna no existía en esos archivos).

### Evaluación ✅

La decisión es correcta. Los registros 2020–2023 no tienen este dato estructuralmente. Al decodificar, las celdas con `"NA"` deben tratarse como ausencia de dato (no aplicar ningún catálogo), mientras que los valores numéricos de 2024–2026 usan el mismo catálogo que `RESULTADO_PCR`.

---

## 3. CLASIFICACION_FINAL → CLASIFICACION_FINAL_COVID

### Lo que dice el catálogo

La hoja **"Cat CLASIFICACION_FINAL_COVID"** tiene 7 claves:

| Clave | Clasificación |
|------:|---------------|
| 1 | CASO DE COVID-19 CONFIRMADO POR ASOCIACIÓN CLÍNICA EPIDEMIOLÓGICA |
| 2 | CASO DE COVID-19 CONFIRMADO POR COMITÉ DE DICTAMINACIÓN |
| 3 | CASO DE SARS-COV-2 CONFIRMADO |
| 4 | INVÁLIDO POR LABORATORIO |
| 5 | NO REALIZADO POR LABORATORIO |
| 6 | CASO SOSPECHOSO |
| 7 | NEGATIVO A SARS-COV-2 |

No existe una hoja con el nombre antiguo `CLASIFICACION_FINAL` en el catálogo.

### Lo que hizo el pipeline

`CLASIFICACION_FINAL` fue renombrada a `CLASIFICACION_FINAL_COVID` en los archivos 2020–2023.

### Evaluación ✅ con observación

El renombrado es correcto: la clasificación diagnóstica de COVID existía antes de 2024 y sus valores son los mismos (1–7 aplicaban igual). Sin embargo, como el catálogo 2024 no incluye la hoja legacy, **no es posible verificar formalmente desde este archivo si los valores 1–7 tenían el mismo significado antes de 2024.** La hipótesis razonable es que sí, dado que la nota en el catálogo solo señala el cambio de `RESULTADO_LAB`, no de `CLASIFICACION_FINAL`.

**Acción recomendada:** Verificar en un archivo de años anteriores (p.ej. catálogo 2022 o 2023 si existe) que los códigos 1–7 de `CLASIFICACION_FINAL` coincidan con los de `CLASIFICACION_FINAL_COVID`.

---

## 4. CLASIFICACION_FINAL_FLU

### Lo que dice el catálogo

La hoja **"Cat CLASIFICACION_FINAL_FLU"** tiene solo 5 claves:

| Clave | Clasificación |
|------:|---------------|
| 3 | CASO DE INFLUENZA CONFIRMADO |
| 4 | INVÁLIDO POR LABORATORIO |
| 5 | NO REALIZADO POR LABORATORIO |
| 6 | CASO SOSPECHOSO |
| 7 | NEGATIVO A INFLUENZA |

**Las claves 1 y 2 no existen en este catálogo.**

### Lo que hizo el pipeline

La columna fue insertada con valor `"NA"` para todos los registros 2020–2023.

### Evaluación ✅ con observación

La inserción es correcta. Para el paso de decodificación, tener en cuenta que los códigos válidos son solo 3–7; si alguna fila de 2024–2026 contiene un 1 o 2 en esta columna, no tendría traducción disponible y debería registrarse como valor inesperado.

---

## 5. RESULTADO_ANTIGENO

### Lo que dice el catálogo

La hoja **"Catálogo RESULTADO_ANTIGENO"** tiene 3 claves:

| Clave | Descripción |
|------:|-------------|
| 1 | POSITIVO A SARS-COV-2 |
| 2 | NEGATIVO A SARS-COV-2 |
| 97 | NO APLICA (CASO SIN MUESTRA) |

### Lo que hizo el pipeline

Esta columna existía en ambos esquemas (legacy y actual) sin cambio de nombre.

### Evaluación ✅

No hay conflicto. El catálogo aplica igual a todos los años. El reemplazo de valores es directo.

---

## Tabla resumen

| Columna | Acción en normalización | Estado | Problema |
|---------|------------------------|--------|----------|
| `RESULTADO_PCR` (ex `RESULTADO_LAB`) | Renombrado 2020–2023 | ⚠️ Crítico | Dos catálogos distintos en la misma columna; el reemplazo debe ser condicional por año |
| `RESULTADO_PCR_COINFECCION` | Insertada como "NA" en 2020–2023 | ✅ Correcto | Misma clave que RESULTADO_PCR para 2024–2026; ignorar "NA" |
| `CLASIFICACION_FINAL_COVID` (ex `CLASIFICACION_FINAL`) | Renombrado 2020–2023 | ✅ Probable correcto | Verificar que valores 1–7 eran iguales antes de 2024 |
| `CLASIFICACION_FINAL_FLU` | Insertada como "NA" en 2020–2023 | ✅ Correcto | Catálogo solo define claves 3–7, no 1–2 |
| `RESULTADO_ANTIGENO` | Sin cambio | ✅ Correcto | Catálogo único, aplicable a todos los años |

---

## Próximo paso recomendado

Antes de ejecutar el reemplazo de valores, el script debe incorporar lógica de **decodificación diferenciada por año** para la columna `RESULTADO_PCR`:

```python
# Pseudocódigo
if anio in [2020, 2021, 2022, 2023]:
    df['RESULTADO_PCR'] = df['RESULTADO_PCR'].map(catalogo_RESULTADO_LAB)
else:
    df['RESULTADO_PCR'] = df['RESULTADO_PCR'].map(catalogo_RESULTADO_PCR)
```

Para todas las demás columnas con catálogo único, el reemplazo es uniforme para todos los años.
