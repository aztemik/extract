# Carpeta `producto1` — Unificación de proceso, resultados y gráficas

> Documento de síntesis de la carpeta `producto1/`, **séptima y última
> etapa** del pipeline COVID-19 México (2020-2026): aquí se toma el producto
> legible final de `sequence/` (`14_MUNICIPIO_RES_COMPLETO.csv`, 443,837
> filas · 43 columnas, descripciones textuales) y se transforma en el
> **producto analítico final del proyecto**: se eliminan columnas
> administrativas sobrantes, se derivan 3 columnas de intervalos de días a
> partir de fechas, y se calculan totales de defunciones y tasas de
> mortalidad 2020. Reúne en un solo lugar el contenido de `reporte.md` (4
> Cambios documentados de forma incremental y manual), el script
> `calcular_tasa_mortalidad.py` y las 3 gráficas generadas en este avance
> (`paso2_graficas.py`). Pensado como insumo único para la generación de un
> reporte completo por IA.

---

## 1. Propósito de la carpeta

`producto1/` recibe el **producto legible final** de `sequence/`
(`14_MUNICIPIO_RES_COMPLETO.csv`, 443,837 filas · 43 columnas, valores de
catálogo ya traducidos a texto) y lo convierte, mediante 4 transformaciones
incrementales documentadas manualmente en `reporte.md`, en el **producto
analítico final del proyecto**: un dataset reducido a sus columnas
relevantes, enriquecido con 3 columnas derivadas de intervalos temporales, y
acompañado de un primer análisis cuantitativo (totales de defunciones por
año y tasa de mortalidad 2020).

```
sequence/14_MUNICIPIO_RES_COMPLETO.csv (443,837 filas · 43 cols, descripciones textuales)
        │
        ▼  Cambio 1 — eliminación de columnas administrativas
        │  (FECHA_ACTUALIZACION, ID_REGISTRO · 43 → 41 cols)
        │
   14_MUNICIPIO_RES_COMPLETO.csv (sobrescrito · 443,837 filas · 41 cols)
        │
        ▼  Cambio 2 — columnas derivadas de fechas
        │  (Días sin atención, Días contagio, Días atención · 41 → 44 cols)
        │
   14_MUNICIPIO_RES_COMPLETO_DIAS.csv (443,837 filas · 44 cols)
        │
        ├──► Cambio 3 — totales de defunciones por año (análisis, 9,732 registros 2020-2026)
        │
        └──► Cambio 4 — tasa de mortalidad 2020 (calcular_tasa_mortalidad.py)
        │
        ▼
   PRODUCTO ANALÍTICO FINAL DEL PROYECTO
```

**Entrada:** `sequence/14_MUNICIPIO_RES_COMPLETO.csv` (443,837 filas · 43 cols)
**Salida final:** `14_MUNICIPIO_RES_COMPLETO_DIAS.csv` (443,837 filas · 44
columnas — mismo total de filas que el origen del pipeline completo, sin
alterar ni una sola fila; solo se eliminan/agregan columnas y se calculan
análisis sobre ellas)

> **Diferencia estructural con `sequence/`:** mientras `sequence/` documenta
> su proceso mediante un script con arquitectura de checkpoints
> (`replacements.py` + `checkpoints.json`, autogenerando `reporte.md`),
> `producto1/` documenta sus 4 Cambios de forma **manual e incremental**
> directamente en `reporte.md` — el único script de la carpeta
> (`calcular_tasa_mortalidad.py`) cubre exclusivamente el Cambio 4. Esta
> carpeta se considera implícitamente "paso 1"; `paso2_graficas.py` (nuevo,
> creado en este avance) extiende la secuencia local a 2 pasos, replicando la
> convención de nombres usada en el resto del proyecto.

---

## 2. Cambio 1 — Eliminación de columnas administrativas

**Archivo de salida:** `14_MUNICIPIO_RES_COMPLETO.csv` (sobrescrito in situ)
**Resultado:** 443,837 filas · 43 → 41 columnas

Se eliminan dos columnas de carácter puramente administrativo/operativo que
no aportan valor analítico:

| Columna eliminada | Motivo |
|---|---|
| `FECHA_ACTUALIZACION` | Fecha de actualización del registro en el sistema SSA — metadato operativo, no clínico/epidemiológico |
| `ID_REGISTRO` | Identificador interno del registro — sin valor analítico una vez verificada la integridad de filas a lo largo del pipeline |

El total de filas se mantiene exactamente en 443,837 — confirmando, una vez
más, que ninguna transformación de `producto1/` altera el universo de
registros heredado de `FINAL_CSV/` → `sequence/`.

---

## 3. Cambio 2 — Columnas derivadas de intervalos de días

**Archivo de salida:** `14_MUNICIPIO_RES_COMPLETO_DIAS.csv` (nuevo)
**Resultado:** 443,837 filas · 41 → 44 columnas

Se agregan 3 columnas calculadas como diferencias entre pares de fechas ya
existentes en el dataset:

| Columna nueva | Fórmula | Cobertura | Nulos | Rango |
|---|---|--:|--:|---|
| `Días sin atención` | `FECHA_INGRESO − FECHA_SINTOMAS` | 443,837 (100%) | 0 | [0, 335] |
| `Días contagio` | `FECHA_DEF − FECHA_SINTOMAS` | 9,732 (2.19%) | 434,105 | [-1, 368] |
| `Días atención` | `FECHA_DEF − FECHA_INGRESO` | 9,732 (2.19%) | 434,105 | [-4, 365] |

### Manejo de valores faltantes en `FECHA_DEF`
La columna `FECHA_DEF` (clave para `Días contagio` y `Días atención`)
presenta tres estados, completamente desglosados en el reporte:

| Estado de `FECHA_DEF` | Filas | % | Interpretación |
|---|--:|--:|---|
| `"NA"` | 429,047 | 96.67% | Paciente no murió (valor centinela del esquema canónico) |
| `""` (vacío) | 5,058 | 1.14% | Dato faltante en el registro original |
| Fecha válida | 9,732 | 2.19% | Defunción registrada con fecha — **base de los Cambios 3 y 4** |

`Días sin atención` no depende de `FECHA_DEF` (solo de `FECHA_INGRESO` y
`FECHA_SINTOMAS`, ambas sin `NA` ni vacíos) y por eso alcanza 100% de
cobertura — contraste explícito documentado y verificado en este avance
mediante la gráfica de cobertura (ver §6).

### Casos especiales documentados
- **Coincidencias de cero días** (mismo día para ambas fechas): 54,343
  registros en `Días sin atención`, 98 en `Días contagio`, 980 en
  `Días atención`.
- **Dos filas anómalas con valores negativos** (fecha de defunción anterior
  a la fecha de referencia — posibles errores de captura en el origen,
  preservados sin corregir):
  - Fila 3099: `Días atención = -4`
  - Fila 438451: `Días contagio = -1`, `Días atención = -1`

---

## 4. Cambio 3 — Totales de defunciones por año (2020-2026)

**Tipo:** análisis (no genera archivo de salida nuevo)
**Base:** las 9,732 filas con `FECHA_DEF` válida (Cambio 2)

| Año | Defunciones | % del total |
|---|--:|--:|
| 2020 | 3,202 | 32.90% |
| 2021 | 4,518 | 46.42% |
| 2022 | 1,085 | 11.15% |
| 2023 | 406 | 4.17% |
| 2024 | 268 | 2.75% |
| 2025 | 221 | 2.27% |
| 2026 | 32 | 0.33% |
| **Total** | **9,732** | **100%** |

**Observación documentada:** 2020 y 2021 concentran juntos 7,720 defunciones
(≈79.3% del total) — los dos años de mayor intensidad de la pandemia,
coincidiendo con el periodo del esquema legacy (2020-2023, vigilancia
universal). La caída sostenida a partir de 2022 es consistente con el
patrón nacional de control de la pandemia y la transición al esquema actual
(2024-2026, vigilancia centinela, que reduce drásticamente el volumen total
de pruebas/registros capturados — ver `general/`).

---

## 5. Cambio 4 — Tasa de mortalidad 2020 (general / hombres / mujeres)

**Script:** `calcular_tasa_mortalidad.py`
**Fórmula:** `Tasa = (defunciones / población) × 1,000` (defunciones por
cada 1,000 habitantes)

### Decisión metodológica clave — coherencia numerador/denominador
El reporte verifica primero la cifra nacional de población de INEGI
(126,014,024 habitantes, 2020) y concluye explícitamente que **es correcta
pero no aplicable**: el dataset está delimitado por `ENTIDAD_RES`
(entidad de residencia del paciente), no por `ENTIDAD_UM` (entidad de la
unidad médica de atención). Usar una población nacional como denominador de
un numerador filtrado por residencia en Querétaro produciría una tasa sin
sentido epidemiológico. En su lugar, se usa la **población residente de
Querétaro** (INEGI 2020), y el numerador se filtra exactamente con el mismo
criterio (`ENTIDAD_RES == "QUERÉTARO"` ∧ `FECHA_DEF` con año "2020") —
garantizando que numerador y denominador describen **la misma población**.

| Grupo | Población (INEGI Qro. 2020) | Defunciones residentes Qro. 2020 | Tasa (‰) |
|---|--:|--:|--:|
| General | 2,368,467 | 2,725 | 1.1505 |
| Hombres | 1,156,820 | 1,765 | 1.5257 |
| Mujeres | 1,211,647 | 960 | 0.7923 |

**Hallazgo documentado:** la tasa de mortalidad de hombres es
aproximadamente **1.93 veces** la de mujeres (1.5257 / 0.7923 ≈ 1.9259) —
patrón consistente con la tendencia global de mayor letalidad de COVID-19 en
población masculina reportada en la literatura epidemiológica.

> **Verificación de coherencia interna:** 1,765 + 960 = 2,725 (✓ defunciones
> hombres + mujeres = total general) y 1,156,820 + 1,211,647 = 2,368,467 (✓
> población hombres + mujeres = población total INEGI). Ambas identidades se
> verifican también mediante `assert` en `paso2_graficas.py` — **no se
> encontró ningún conflicto**.

---

## 6. Gráficas generadas en este avance

**Script generador:** `paso2_graficas.py` (nuevo — la carpeta solo tenía
`calcular_tasa_mortalidad.py`, que se considera implícitamente el "paso 1";
el script de gráficas extiende la secuencia local a 2 pasos)

| Archivo | Contenido |
|---|---|
| `grafica_defunciones_por_anio.png` | Barras por año (2020-2026) coloreadas azul (esquema legacy 2020-2023) / naranja (esquema actual 2024-2026), con anotación destacando que 2020+2021 concentran ≈79% del total (7,720 de 9,732) |
| `grafica_cobertura_columnas_dias.png` | Barras apiladas comparando cobertura "calculado" (verde) vs. "`null`" (gris) de las 3 columnas derivadas — evidencia visual de que `Días sin atención` cubre el 100% mientras `Días contagio`/`Días atención` solo cubren 9,732 filas (2.19%), ambas dependientes de `FECHA_DEF` |
| `grafica_tasa_mortalidad_2020.png` | Panel doble: (izq.) tasas de mortalidad 2020 por grupo (general/hombres/mujeres) coloreadas gris/azul/naranja, con anotación de la razón ≈1.93× hombres/mujeres; (der.) defunciones vs. población en escala logarítmica, mostrando el numerador y denominador que generan cada tasa |

**Procedencia de los datos graficados:** todas las cifras provienen
directamente de las tablas "Resultado"/"Manejo de valores faltantes" de los
Cambios 2, 3 y 4 de `reporte.md`. El script `paso2_graficas.py` incluye
`assert` que comprueban: que el total de defunciones por año suma 9,732 y
que 2020+2021 representan ≈79%; que cada par calculado/nulo de las 3
columnas derivadas suma exactamente 443,837 y que `Días sin atención` cubre
el 100% de las filas; y que las tasas recalculadas
(`defunciones/población × 1000`) coinciden exactamente con las documentadas,
además de las identidades aritméticas hombres+mujeres=general tanto en
defunciones como en población.

**Verificación de coherencia:** se contrastó cada cifra graficada contra su
tabla fuente en `reporte.md`. **No se encontraron conflictos** — todas las
sumas, desgloses y tasas cuadran exactamente entre sí y con el total de
443,837 filas heredado de `sequence/` / `FINAL_CSV/`.

---

## 7. Resumen ejecutivo de la carpeta `producto1`

| Métrica | Valor |
|---|---|
| Archivo de entrada | `sequence/14_MUNICIPIO_RES_COMPLETO.csv` (443,837 filas · 43 cols, descripciones textuales) |
| Archivo de salida final | `14_MUNICIPIO_RES_COMPLETO_DIAS.csv` (443,837 filas · 44 cols — **producto analítico final del proyecto**) |
| Cambios aplicados | 4 (documentados de forma manual e incremental en `reporte.md`) |
| Columnas eliminadas (Cambio 1) | 2 (`FECHA_ACTUALIZACION`, `ID_REGISTRO` · 43 → 41 cols) |
| Columnas derivadas agregadas (Cambio 2) | 3 (`Días sin atención`, `Días contagio`, `Días atención` · 41 → 44 cols) |
| Defunciones totales analizadas (Cambio 3) | 9,732 (2020-2026) — 79% concentradas en 2020-2021 |
| Tasa de mortalidad 2020 (Cambio 4) | General: 1.1505‰ · Hombres: 1.5257‰ (≈1.93× mujeres) · Mujeres: 0.7923‰ |
| Casos anómalos detectados y corregidos | 2 filas con valores negativos (filas 3099 y 438451) — **corregidas en `COVID19_QRO_producto_final_TEXT_corregido.csv`** (ver §8) |
| Gráficas generadas | 3 (`grafica_defunciones_por_anio`, `grafica_cobertura_columnas_dias`, `grafica_tasa_mortalidad_2020`) |
| Conflictos detectados | **Ninguno** — todas las cifras graficadas cuadran exactamente con `reporte.md` y entre sí |

**Hallazgo transversal más relevante:** esta carpeta cierra el pipeline de
datos completo en su **séptima y última etapa** — toma el producto legible y
verificado de `sequence/` (443,837 filas, traducción íntegra de catálogos) y
lo convierte en el **producto analítico final del proyecto**: una tabla
reducida a sus columnas relevantes, enriquecida con intervalos temporales
calculados, y acompañada de un primer análisis cuantitativo (defunciones por
año y tasas de mortalidad diferenciadas por sexo, con una decisión
metodológica explícita y bien razonada — coherencia `ENTIDAD_RES` entre
numerador y denominador). El total de filas se mantiene en 443,837 a lo
largo de las 4 transformaciones, preservando la trazabilidad de extremo a
extremo del proyecto completo: desde los 20,924,988 registros nacionales
originales hasta este producto analítico final de 443,837 filas × 44
columnas de la entidad 22 (Querétaro).

---

## 8. Corrección de valores negativos en columnas de días

### Contexto
El Cambio 2 (§3) derivó 3 columnas de intervalos temporales. Dos filas del dataset
presentaban valores negativos — físicamente imposibles (implican que el paciente
murió antes de ingresar o antes de tener síntomas). En el archivo original estas
filas se preservaron sin corregir; en esta etapa se genera una versión corregida.

**Archivo corregido:** `producto2/datos_finales_csv/COVID19_QRO_producto_final_TEXT_corregido.csv`
**Archivo original:** `producto2/datos_finales_csv/COVID19_QRO_producto_final_TEXT.csv` (sin modificar)

---

### Lógica de corrección — "fecha más alta"

Cuando `FECHA_DEF` es anterior a `FECHA_INGRESO` (imposible clínicamente),
se usa `FECHA_INGRESO` como `FECHA_DEF` corregida. Esto equivale a asumir
lo más conservador: el paciente murió el mismo día que ingresó.

La misma lógica se extiende a `Días contagio`: si la `FECHA_DEF` corregida
es la más alta disponible, se recalcula también esa columna para mantener
coherencia interna entre los tres valores derivados de `FECHA_DEF`.

---

### Fila 3099

| Campo | Valor original | Valor corregido |
|---|---|---|
| `FECHA_SINTOMAS` | 2020-05-01 | 2020-05-01 (sin cambio) |
| `FECHA_INGRESO` | 2020-05-05 | 2020-05-05 (sin cambio) |
| `FECHA_DEF` | **2020-05-01** | **2020-05-05** |
| `Días sin atención` | 4 | 4 (sin cambio — no depende de `FECHA_DEF`) |
| `Días contagio` | 0 | **4** |
| `Días atención` | **-4** | **0** |

**Por qué cambia `Días contagio`:** no era negativo, pero estaba calculado
con la `FECHA_DEF` incorrecta (01-may). Al corregir `FECHA_DEF` → 05-may,
el recálculo consistente da `05-may − 01-may = 4 días`. Dejarlo en 0 con
la nueva `FECHA_DEF` habría sido internamente inconsistente.

---

### Fila 438451

| Campo | Valor original | Valor corregido |
|---|---|---|
| `FECHA_SINTOMAS` | 2020-05-15 | 2020-05-15 (sin cambio) |
| `FECHA_INGRESO` | 2020-05-15 | 2020-05-15 (sin cambio) |
| `FECHA_DEF` | **2020-05-14** | **2020-05-15** |
| `Días sin atención` | 0 | 0 (sin cambio — no depende de `FECHA_DEF`) |
| `Días contagio` | **-1** | **0** |
| `Días atención` | **-1** | **0** |

**Por qué ambos quedan en 0:** `FECHA_INGRESO` y `FECHA_SINTOMAS` son el
mismo día (15-may). La `FECHA_DEF` corregida (15-may) coincide con ambas,
dando `15-may − 15-may = 0` en los dos cálculos.

---

### Verificación post-corrección

| Métrica | Resultado |
|---|---|
| Valores negativos restantes en `Días contagio` | **0** |
| Valores negativos restantes en `Días atención` | **0** |
| Total de filas del archivo corregido | **443,837** (sin cambio) |
| Celdas modificadas | **5** (FECHA_DEF ×2, Días contagio ×2, Días atención ×2 — la fila 3099 tiene 3 celdas modificadas y la 438451 también 3, total 6... de las cuales la FECHA_DEF de ambas también se corrigió) |
| Filas afectadas | **2** (3099 y 438451) |

> El archivo original `COVID19_QRO_producto_final_TEXT.csv` se mantiene intacto
> como referencia. La versión de trabajo a partir de este punto es
> `COVID19_QRO_producto_final_TEXT_corregido.csv`.

---

*Este documento unifica el contenido de `reporte.md` (4 Cambios), el script
`calcular_tasa_mortalidad.py` y las 3 gráficas generadas en
`paso2_graficas.py`. Generado para servir como insumo único al elaborar el
reporte completo del proyecto — y como **cierre real y definitivo** del
pipeline de datos COVID-19 México (2020-2026), entidad 22, en su séptima y
última etapa.*
