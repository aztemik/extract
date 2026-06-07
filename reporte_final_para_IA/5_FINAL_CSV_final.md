# Carpeta `FINAL_CSV` — Unificación de proceso, resultados y gráficas

> Documento de síntesis de la carpeta `FINAL_CSV/`, quinto eslabón del
> pipeline COVID-19 México (2020-2026): aquí se concatenan los dos productos
> finales de las ramas paralelas (`nac_res_22` y `um_22`) en el **archivo
> definitivo del proyecto** y se verifica su integridad. Reúne en un solo
> lugar el contenido de los 2 scripts (`pasoN_*.py`), su reporte
> (`reporte_concatenacion_final.md`) y las 2 gráficas generadas en este
> avance (`paso3_graficas.py`). Pensado como insumo único para la generación
> de un reporte completo por IA.

---

## 1. Propósito de la carpeta

`FINAL_CSV/` recibe los productos finales de las dos ramas paralelas
—`nac_res_22` (438,357 registros) y `um_22` (5,480 registros)— y las une en
un único CSV definitivo: **`COVID19MEXICO_entidad22_final.csv`** (443,837
filas · 43 columnas), que constituye el **producto final consolidado del
proyecto** para la entidad 22 (Querétaro).

```
CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_dedup.csv  (438,357)  ─┐
                                                                       ├──[paso1: concatenar]──► COVID19MEXICO_entidad22_final.csv (443,837)
CSVs_FINAL_um_22/COVID19MEXICO_um22_dedup.csv             (  5,480)  ─┘                              │
                                                                                  [paso2: análisis de duplicados]
                                                                                              ▼
                                                                                   0 duplicados — INTEGRIDAD OK
```

**Entradas:**
- `CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_dedup.csv` (438,357 filas)
- `CSVs_FINAL_um_22/COVID19MEXICO_um22_dedup.csv` (5,480 filas)

**Salida final:** `FINAL_CSV/COVID19MEXICO_entidad22_final.csv` (**443,837**
filas · 43 columnas — esquema canónico, periodo 2020-2026)

### Por qué la unión es disjunta por diseño (no requiere deduplicación adicional)
El criterio UM==22 exige `ENTIDAD_NAC != "22" AND ENTIDAD_RES != "22"` —
condición que **excluye por definición** cualquier registro capturado por el
criterio NAC/RES==22. Los dos conjuntos de entrada son disjuntos: ningún
`ID_REGISTRO` puede aparecer en ambos. Esta es la misma justificación lógica
ya usada (y verificada empíricamente) en `nac_res_um_suma/final.md` §1 — aquí
se reutiliza para explicar por qué la concatenación directa, sin
deduplicación cross-pipeline, es la operación correcta.

---

## 2. Paso 1 — Concatenación final

**Script:** `paso1_concatenacion.py`
**Salida:** `COVID19MEXICO_entidad22_final.csv`
**Gráfica:** `grafica_composicion_final.png`

### Qué hace el script
Lee los dos archivos finales deduplicados (`…_nac_res_22_dedup.csv` y
`…_um22_dedup.csv`) por chunks de 50,000 filas y los escribe secuencialmente
en un único CSV de salida (`mode="w"` para el primer chunk del primer
archivo, `mode="a"` para el resto), preservando el esquema canónico de 43
columnas. Opera en streaming — RAM delta de solo +5 MB.

### Resultado (verificado)

| Métrica | Valor |
|---|--:|
| Fuente 1 — NAC/RES==22 (`…_nac_res_22_dedup.csv`) | 438,357 filas |
| Fuente 2 — UM==22 (`…_um22_dedup.csv`) | 5,480 filas |
| **Total filas concatenadas** | **443,837** |
| Tiempo de ejecución | 3.2 s |
| RAM delta | +5 MB |

### Composición del archivo final

| Componente | Filas | % |
|---|--:|--:|
| NAC/RES == 22 (nacidos o residentes en Qro.) | 438,357 | 98.77% |
| UM == 22 (foráneos atendidos en Qro.) | 5,480 | 1.23% |
| **Total** | **443,837** | **100%** |

> *Nota: el reporte original mostraba estos pesos redondeados como 98.76% /
> 1.24% — un desfase de 0.01 pp respecto al redondeo correcto de las cifras
> absolutas verificadas (438,357 ÷ 443,837 y 5,480 ÷ 443,837 = 98.77% /
> 1.23%). **Esta inconsistencia ya fue corregida directamente en
> `reporte_concatenacion_final.md`** a petición del usuario — ver §5 para el
> detalle de la corrección aplicada.*

### Gráfica generada
`grafica_composicion_final.png` — gráfica de pastel mostrando el peso de
cada pipeline de origen dentro del archivo final consolidado: NAC/RES==22
domina con 98.77% (438,357 filas), mientras que los pacientes foráneos
(UM==22) representan apenas 1.23% (5,480 filas) — la "rebanada" es visible
pero proporcionalmente diminuta, ilustrando que la inmensa mayoría de los
casos vinculados a Querétaro corresponden a personas nacidas o residentes
en la entidad, no a atención médica a foráneos.

---

## 3. Paso 2 — Análisis de duplicados (verificación de integridad)

**Script:** `paso2_analisis_duplicados.py`
**Entrada:** `COVID19MEXICO_entidad22_final.csv` (443,837 filas)
**Gráfica:** `grafica_verificacion_integridad.png`

### Qué hace el script
Aplica el mismo algoritmo de deduplicación cross-chunk (`set seen_ids` +
`duplicated(keep="first")`) usado en `general/paso4_deduplicacion.py` y
`nac_res_22/paso3_deduplicacion.py`, pero esta vez como **verificación**, no
como filtro: confirma que el archivo concatenado no contiene ningún
`ID_REGISTRO` repetido entre ambos pipelines de origen.

### Resultado (verificado)

| Métrica | Valor |
|---|--:|
| Total filas analizadas | 443,837 |
| Duplicados encontrados | **0 (0.0000 %)** |
| Filas únicas | 443,837 |
| Tiempo de ejecución | 1.5 s |
| RAM final | 96 MB (delta: +29 MB) |

**Resultado textual del script:** `INTEGRIDAD OK — sin duplicados, la unión
es disjunta por diseño.`

### Interpretación
El resultado de **0 duplicados** confirma empíricamente lo que el diseño
lógico de los criterios de filtrado ya garantizaba (ver §1): los conjuntos
NAC/RES==22 y UM==22 son mutuamente excluyentes. Esto cierra el ciclo de
validación de integridad iniciado en `nac_res_um_suma/` (donde se confirmó
que la *suma* de ambos pipelines coincide exacto con el maestro) — aquí se
demuestra, a nivel de registro individual, que esa suma no esconde ningún
doble conteo.

### Gráfica generada
`grafica_verificacion_integridad.png` — comparación de barras entre "filas
analizadas" (443,837), "duplicados encontrados" (0 — barra prácticamente
invisible) y "filas únicas" (443,837, idéntica a la primera), con una
anotación que resalta visualmente el resultado "0 duplicados" como prueba de
que la unión es disjunta por diseño.

---

## 4. Producto final del proyecto

| Métrica | Valor |
|---|---|
| Nombre del archivo | `COVID19MEXICO_entidad22_final.csv` |
| Columnas | 43 (esquema canónico) |
| Filas | 443,837 |
| Cobertura | Entidad 22 (Querétaro) — todos los vínculos posibles (nacimiento, residencia, atención médica) |
| Periodo | 2020 – 2026 |
| Duplicados | 0 — integridad verificada |
| Coincidencia con el maestro | Exacta (diferencia = 0 — verificada en `nac_res_um_suma/final.md` §3) |

Este archivo es el **producto final consolidado** del proyecto: contiene,
sin solapamientos ni duplicados, la totalidad de los registros COVID-19
(2020-2026) vinculados de cualquier forma a la entidad 22 — ya sea por
nacimiento, residencia o atención médica en Querétaro.

---

## 5. Conflictos detectados y corregidos en el reporte original

Siguiendo la instrucción de contrastar cada cifra contra los resultados ya
publicados, se detectaron **dos inconsistencias menores dentro del propio
`reporte_concatenacion_final.md`** (no entre carpetas — eran internas a este
reporte). Ambas fueron reportadas al usuario, quien solicitó corregirlas
directamente en el documento original; **las correcciones ya están
aplicadas** en `reporte_concatenacion_final.md`.

### 5.1 — Redondeo de porcentajes de composición (§5 del reporte) — CORREGIDO
El reporte indicaba que NAC/RES==22 representaba **98.76%** y UM==22
**1.24%** del archivo final. El cálculo preciso sobre las cifras absolutas
ya verificadas (438,357 y 5,480 sobre 443,837) da:

```
438,357 / 443,837 × 100 = 98.7653...%  → redondea a 98.77%
  5,480 / 443,837 × 100 =  1.2347...%  → redondea a  1.23%
```

El reporte mostraba **98.76% / 1.24%** (desfase de 0.01 pp respecto al
redondeo correcto, probablemente un error de transcripción o truncamiento
manual) — **se corrigió el bloque "Composición del archivo" a 98.77% /
1.23%**, que es además el valor que ya usaba `paso3_graficas.py` (con
`assert` que lo fija en esos valores). Las cifras absolutas y su suma
siempre fueron correctas; solo el redondeo del porcentaje difería.

### 5.2 — Delta de memoria contradictorio dentro del mismo reporte (§4) — CORREGIDO
La tabla de resultados del paso 2 indicaba `RAM final: 96 MB (delta: +29 MB)`,
pero el párrafo explicativo inmediatamente debajo afirmaba: *"El delta de
**+211 MB** corresponde al crecimiento del set `seen_ids`..."* — dos cifras
de delta de memoria (**+29 MB** vs. **+211 MB**) que se contradecían entre sí
en el mismo documento (de hecho, +211 MB era aritméticamente imposible dado
un "RAM final" de 96 MB, ya que implicaría una RAM previa negativa). Es
probable que el párrafo explicativo se hubiera copiado de una ejecución
distinta (p. ej. sobre un set mucho más grande, como el de
`general/paso4_deduplicacion.py`, que maneja ~21M de IDs) y no se hubiera
actualizado al transcribir la tabla de resultados de esta ejecución sobre
443,837 filas. **Se corrigió el párrafo explicativo de "+211 MB" a "+29 MB"**,
quedando ahora consistente con la tabla y con el "RAM final: 96 MB" reportado
(96 − 29 = 67 MB de RAM previa, una cifra plausible).

> **Ninguno de los dos conflictos afectaba cifras de negocio** (filas,
> duplicados, columnas, tiempos de ejecución, totales) — eran discrepancias
> de redondeo/transcripción en métricas secundarias (un porcentaje derivado y
> una métrica de memoria). El dataset final (443,837 filas, 0 duplicados,
> coincidencia exacta con el maestro) permanece íntegro y correcto; solo se
> ajustó el texto descriptivo del reporte para que sea internamente
> consistente y coincida con el redondeo correcto de sus propias cifras.

---

## 6. Gráficas generadas en este avance

**Script generador:** `paso3_graficas.py` (nuevo — extiende la secuencia
local de la carpeta de 2 a 3 pasos)

| Archivo | Corresponde a | Contenido |
|---|---|---|
| `grafica_composicion_final.png` | paso1 | Composición del archivo final: 438,357 (98.77%) NAC/RES==22 vs. 5,480 (1.23%) UM==22 |
| `grafica_verificacion_integridad.png` | paso2 | Verificación de integridad: 443,837 filas analizadas = 443,837 únicas, 0 duplicados — confirma unión disjunta |

**Procedencia de los datos graficados:** todas las cifras absolutas provienen
directamente de las tablas ya publicadas y verificadas en
`reporte_concatenacion_final.md` §3-§5. El script `paso3_graficas.py` incluye
`assert` que comprueban que las sumas coinciden con los totales documentados
(438,357 + 5,480 = 443,837; 443,837 − 0 = 443,837 filas únicas) y que el
porcentaje recalculado da exactamente 98.77% / 1.23%.

**Verificación de coherencia:** se contrastó cada cifra absoluta contra su
tabla fuente. **No se encontraron conflictos en las cifras absolutas** —
todas cuadran exactamente entre sí y con `nac_res_um_suma/final.md`. Sí se
detectaron dos inconsistencias **internas al propio reporte** de esta
carpeta (un redondeo de porcentaje y un delta de memoria contradictorio),
ambas de naturaleza menor y sin impacto en resultados de negocio — **se
reportaron al usuario y, a su solicitud, ya fueron corregidas directamente
en `reporte_concatenacion_final.md`** (ver §5 para el detalle de cada
corrección).

---

## 7. Resumen ejecutivo de la carpeta `FINAL_CSV`

| Métrica | Valor |
|---|---|
| Archivos de entrada | 2 (productos finales de `nac_res_22` y `um_22`) |
| Registros de entrada | 438,357 + 5,480 = 443,837 |
| Operación | Concatenación directa (sin deduplicación adicional — unión disjunta por diseño) |
| Duplicados encontrados | 0 (0.0000%) — integridad verificada |
| **Producto final del proyecto** | **`COVID19MEXICO_entidad22_final.csv` — 443,837 filas · 43 columnas** |
| Coincidencia con el maestro | Exacta (0 de diferencia) |
| Gráficas generadas | 2 (`grafica_composicion_final`, `grafica_verificacion_integridad`) |
| Conflictos detectados y corregidos | 2 menores, internos al reporte de esta carpeta — ya corregidos en `reporte_concatenacion_final.md` a solicitud del usuario (ver §5; no afectaban cifras de negocio) |

**Hallazgo transversal más relevante:** esta carpeta cierra el ciclo de
construcción del dataset — el archivo `COVID19MEXICO_entidad22_final.csv` es
el **producto consolidado y definitivo** de todo el pipeline de filtrado y
deduplicación de la entidad 22. Su integridad queda demostrada en dos
niveles independientes: (a) lógico/estructural (los criterios de filtrado son
disjuntos por diseño) y (b) empírico (0 duplicados detectados al analizar
los 443,837 `ID_REGISTRO` uno por uno). Sumado a la coincidencia exacta con
el maestro ya validada en `nac_res_um_suma/`, el dataset queda completamente
verificado de extremo a extremo.

---

*Este documento unifica el contenido de los 2 scripts originales
(`paso1`-`paso2`), su reporte y las 2 gráficas generadas en
`paso3_graficas.py`. Generado para servir como insumo único al elaborar el
reporte completo del proyecto.*
