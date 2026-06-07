# Carpeta `nac_res_22` — Unificación de proceso, resultados y gráficas

> Documento de síntesis de la carpeta `nac_res_22/`, segundo eslabón del
> pipeline COVID-19 México (2020-2026). Reúne en un solo lugar el contenido de
> los 3 scripts (`pasoN_*.py`), sus 3 reportes (`reporte_*.md`) y las 3
> gráficas generadas en este avance (`paso4_graficas.py`). Pensado como
> insumo único para la generación de un reporte completo por IA.

---

## 1. Propósito de la carpeta

`nac_res_22/` recibe la salida de `general/` (`CSV_DEDUPLICADOS/`, 7 archivos,
20,924,988 registros, esquema canónico de 43 columnas) y reduce el universo
nacional a los casos vinculados a la **entidad 22 (Querétaro)** —ya sea por
nacimiento o por residencia—, produciendo el primero de los dos productos
intermedios que después se sumarán en `FINAL_CSV/`.

```
CSV_DEDUPLICADOS/  ──[paso1: filtrar ENTIDAD_NAC==22 OR ENTIDAD_RES==22]──┐
  (20,924,988 filas)                                                      ▼
                                                          CSV_FILTRADOS_nac_res_22/
                                                          (444,278 filas · 43 cols)
                                                                          │
                              ──[paso2: concatenar 7 archivos en orden 2020→2026]──┐
                                                                                    ▼
                                                          COVID19MEXICO_nac_res_22_concat.csv
                                                          (444,278 filas)
                                                                                    │
                              ──[paso3: deduplicar globalmente cross-año]──────────┘
                                                                                    ▼
                                                          COVID19MEXICO_nac_res_22_dedup.csv
                                                          (438,357 filas — PRODUCTO FINAL)
```

**Entrada:** `CSV_DEDUPLICADOS/` (salida del paso4 de `general/`; 20,924,988 registros)
**Salida final:** `CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_dedup.csv` (**438,357** registros únicos · 43 columnas)

---

## 2. Paso 1 — Filtrado por entidad y residencia 22

**Script:** `paso1_filtrado.py` · **Reporte:** `reporte_filtrado.md`
**Salida:** `CSV_FILTRADOS_nac_res_22/` (7 archivos × 43 columnas)
**Gráficas:** `grafica_paso1_filtrado_por_anio.png`, `grafica_paso1_composicion_vinculo.png`

### Qué hace el script
Procesa los 7 archivos de `CSV_DEDUPLICADOS/` por chunks de 50,000 filas y
conserva únicamente los registros que cumplen:

```python
mask = (ENTIDAD_NAC.strip() == "22") | (ENTIDAD_RES.strip() == "22")
```

El `.strip()` elimina espacios o caracteres invisibles antes de comparar. El
criterio es **inclusivo (OR)**: basta con nacimiento o residencia en Querétaro.
El script cuenta por separado `n_nac` y `n_res` para poder desglosar el
resultado por tipo de vínculo.

### Correcciones aplicadas al script (documentadas en el reporte)
| Problema original | Corrección aplicada |
|---|---|
| Docstring/banner decían "Paso 3" | Corregido a "Paso 1" |
| `write_header = False` incondicional | Solo se activa al escribir un chunk con filas |
| Sin desglose NAC / RES | Se agregaron contadores `n_nac` y `n_res` separados |

### Resultados numéricos (verificados — ver tabla "Resultado por archivo")

| Archivo | Entrada | NAC==22 | RES==22 | Ambas==22 | Pasaron | % |
|---|--:|--:|--:|--:|--:|:-:|
| 2020 | 3,868,396 | 46,593 | 71,451 | 41,918 | 76,126 | 1.97% |
| 2021 | 8,830,345 | 109,866 | 154,917 | 100,759 | 164,024 | 1.86% |
| 2022 | 6,451,944 | 95,593 | 134,767 | 89,904 | 140,456 | 2.18% |
| 2023 | 1,222,219 | 26,910 | 39,898 | 25,752 | 41,056 | 3.36% |
| 2024 | 177,618 | 7,065 | 9,657 | 6,834 | 9,888 | 5.57% |
| 2025 | 157,142 | 4,198 | 5,748 | 4,024 | 5,922 | 3.77% |
| 2026 | 217,324 | 4,855 | 6,579 | 4,628 | 6,806 | 3.13% |
| **Total** | **20,924,988** | **295,080** | **423,017** | **273,819** | **444,278 (2.12%)** | |

> "Ambas == 22" se obtiene por inclusión-exclusión: `NAC + RES − total_pasaron`.

### Composición del vínculo (444,278 registros)

| Vínculo | Registros | % |
|---|--:|:-:|
| Solo nació en Qro. (NAC, no RES) | 21,261 | 4.79% |
| Solo reside en Qro. (RES, no NAC) | 149,198 | 33.58% |
| Nació **y** reside en Qro. | 273,819 | 61.63% |
| **Total** | **444,278** | **100%** |

### Interpretación
- La mayoría (61.6%) son personas nacidas **y** residentes en Querétaro;
  33.6% son personas nacidas en otro estado que residen en Querétaro al
  momento del diagnóstico (posible movilidad/migración interna o atención
  médica fuera de su entidad de origen); el grupo más pequeño (4.8%) son
  queretanos de nacimiento que residen en otro estado.
- El **% filtrado por año crece de 1.97% (2020) a 5.57% (2024)**, pero esto
  **no** refleja un aumento real de casos en Querétaro: el denominador
  nacional cayó drásticamente (de ~20 M registros/año en 2020-2022 a ~550 K
  en 2024-2026) por la transición de vigilancia universal a vigilancia
  centinela a nivel nacional — el mismo fenómeno documentado en
  `general/reporte_analisis_encabezados.md` (esquemas 40 vs. 42 columnas).

### Gráficas generadas
- `grafica_paso1_filtrado_por_anio.png` — barras con los registros filtrados
  por año (color azul = 2020-2023 / vigilancia universal, naranja = 2024-2026
  / vigilancia centinela) y una línea en el eje derecho con el % que esos
  registros representan del total nacional de cada año, evidenciando que el
  pico de 5.57% en 2024 es un artefacto del cambio de denominador, no un
  aumento real de casos.
- `grafica_paso1_composicion_vinculo.png` — gráfica de pastel con los tres
  tipos de vínculo (solo nacimiento, solo residencia, ambos) y su peso
  relativo y absoluto sobre los 444,278 registros filtrados.

---

## 3. Paso 2 — Concatenación de archivos filtrados

**Script:** `paso2_concatenacion.py` · **Reporte:** `reporte_concatenacion.md`
**Salida:** `CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_concat.csv`

### Qué hace el script
Une los 7 archivos de `CSV_FILTRADOS_nac_res_22/` en un único CSV longitudinal,
**en orden cronológico 2020 → 2026**, sin modificar ni eliminar ningún
registro — opera en streaming (lee y escribe por chunks, sin acumular nada en
memoria) por lo que el consumo de RAM se mantiene estable en 88 MB desde el
tercer archivo. La deduplicación cross-año queda delegada al paso3.

### Resultados numéricos (verificados — ver tabla "Resultado por archivo")

| Archivo | Filas leídas | % del total |
|---|--:|:-:|
| 2020 | 76,126 | 17.14% |
| 2021 | 164,024 | 36.92% |
| 2022 | 140,456 | 31.62% |
| 2023 | 41,056 | 9.24% |
| 2024 | 9,888 | 2.23% |
| 2025 | 5,922 | 1.33% |
| 2026 | 6,806 | 1.53% |
| **Total** | **444,278** | **100%** |

Tiempo total: 3.3 s · RAM máxima: 88 MB (estable desde el tercer archivo).

### Interpretación
2021 y 2022 concentran casi el 70% del total (olas Delta y Ómicron en
Querétaro); 2024-2026 suman apenas ~5% por la transición a vigilancia
centinela. El propio `reporte_concatenacion.md` ya incluye un gráfico de
barras en ASCII con esta distribución.

### Sin gráfica adicional propia (evita redundancia)
Las cifras de "filas leídas por archivo" de este paso son **idénticas** a las
de "filas que pasaron el filtro" del paso1 (76,126 / 164,024 / … / 6,806 — el
script solo concatena, no agrega ni quita registros). Generar una segunda
gráfica de barras por año duplicaría exactamente `grafica_paso1_filtrado_por_anio.png`.
Esa gráfica —junto con el gráfico ASCII ya presente en `reporte_concatenacion.md`—
cubre adecuadamente la distribución por año también para este paso.

---

## 4. Paso 3 — Deduplicación global cross-año

**Script:** `paso3_deduplicacion.py` · **Reporte:** `reporte_deduplicacion.md`
**Entrada:** `COVID19MEXICO_nac_res_22_concat.csv` (444,278 filas)
**Salida:** `COVID19MEXICO_nac_res_22_dedup.csv` (**438,357 filas — producto final del pipeline**)
**Gráfica:** `grafica_paso3_deduplicacion_global.png`

### Qué hace el script
Aplica el mismo algoritmo de `general/paso4_deduplicacion.py` (set acumulado
`seen_ids`, descarte cross-chunk + interno por `duplicated(keep="first")`),
pero esta vez **sobre el archivo concatenado de los 7 años**, detectando IDs
que se repiten **entre archivos anuales distintos** — algo que el paso4 de
`general/` no podía detectar porque deduplicaba año por año de forma aislada.

### Resultado (verificado)

| Métrica | Valor |
|---|--:|
| Filas de entrada (concatenado) | 444,278 |
| Duplicados eliminados | 5,921 (1.333%) |
| **Filas en archivo final** | **438,357** |
| Tiempo de ejecución | 3.7 s |
| Memoria final | 104 MB (delta +37 MB) |

### Interpretación: duplicados cross-año
El paso4 de `general/` ya había confirmado que **cada archivo anual no
contiene IDs repetidos internamente** (0 duplicados). Por tanto, los 5,921
duplicados detectados aquí son exclusivamente **cross-año**: el mismo
`ID_REGISTRO` aparece en los filtrados de dos o más años distintos, porque la
SSA re-publica registros de años anteriores con información actualizada
(resultado de laboratorio tardío, corrección diagnóstica, actualización de
estado vital) dentro del catálogo del año siguiente. La estrategia de
conservar la **primera aparición** (año más antiguo, con la fecha de ingreso
original) es la correcta para no contar dos veces al mismo paciente.

### Producto final del pipeline `nac_res_22`

| Métrica | Valor |
|---|---|
| Columnas | 43 (esquema canónico) |
| Filas | 438,357 |
| Reducción vs. concatenado | −5,921 (−1.333%) |
| Reducción vs. universo nacional | −20,486,631 frente a 20,924,988 originales |
| Cobertura | `ENTIDAD_NAC == "22"` OR `ENTIDAD_RES == "22"` |

### Gráfica generada
`grafica_paso3_deduplicacion_global.png` — comparación de barras entre el
archivo concatenado (444,278) y el archivo final deduplicado (438,357), con
una anotación que resalta la reducción de 5,921 registros (−1.333%) atribuible
exclusivamente a duplicados cross-año.

---

## 5. Gráficas generadas en este avance

**Script generador:** `paso4_graficas.py` (nuevo — extiende la secuencia local de la carpeta de 3 a 4 pasos)

| Archivo | Corresponde a | Contenido |
|---|---|---|
| `grafica_paso1_filtrado_por_anio.png` | paso1 | Registros filtrados por año (color según esquema de vigilancia) + % del total nacional anual (línea, eje derecho) |
| `grafica_paso1_composicion_vinculo.png` | paso1 | Composición del vínculo con la entidad 22: solo nacimiento / solo residencia / ambos |
| `grafica_paso3_deduplicacion_global.png` | paso3 | Comparación concatenado (444,278) → final deduplicado (438,357), con la reducción cross-año (−5,921, −1.333%) resaltada |

**Procedencia de los datos graficados:** todas las cifras provienen
directamente de las tablas ya publicadas y verificadas en `reporte_filtrado.md`
y `reporte_deduplicacion.md`. El script `paso4_graficas.py` incluye `assert`
que comprueban que las sumas de cada serie coinciden con los totales
documentados (444,278 filtrados, 438,357 finales, 5,921 duplicados, 444,278
en la composición del vínculo).

**Verificación de coherencia:** se contrastó cada cifra contra su tabla fuente
(`reporte_filtrado.md` tablas "Resultado por archivo" e "Interpretación de los
contadores"; `reporte_deduplicacion.md` tabla "Resultado"). **No se
encontraron conflictos.**

**Paso 2 sin gráfica propia:** su distribución por año es numéricamente
idéntica a la del paso1 (la concatenación no agrega ni elimina registros);
generar una segunda gráfica de barras duplicaría `grafica_paso1_filtrado_por_anio.png`
sin aportar información nueva — el propio reporte del paso2 ya incluye un
gráfico de barras en ASCII con esa misma distribución.

---

## 6. Resumen ejecutivo de la carpeta `nac_res_22`

| Métrica | Valor |
|---|---|
| Archivos de entrada | 7 (`CSV_DEDUPLICADOS/`, salida de `general/`) |
| Registros de entrada | 20,924,988 |
| Criterio de filtrado | `ENTIDAD_NAC == "22"` OR `ENTIDAD_RES == "22"` |
| Registros tras filtrado | 444,278 (2.12% del total nacional) |
| Composición del vínculo | 61.63% ambas · 33.58% solo residencia · 4.79% solo nacimiento |
| Registros tras concatenación | 444,278 (sin cambios — solo unión cronológica) |
| Duplicados cross-año eliminados | 5,921 (1.333%) |
| **Registros en producto final** | **438,357** |
| Archivo de salida final | `CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_dedup.csv` (43 cols) |
| Gráficas generadas | 3 (`grafica_paso1_*` ×2, `grafica_paso3_*` ×1) |

**Hallazgo transversal más relevante:** este pipeline introduce la
**deduplicación cross-año** como concepto nuevo respecto a `general/` — un
fenómeno invisible al procesar cada año de forma aislada (paso4 de `general`
encontró 0 duplicados) pero que emerge necesariamente al concatenar varios
años de un mismo subconjunto poblacional, porque la SSA re-publica registros
corregidos en catálogos posteriores. El 1.333% de reducción aquí observado es
la huella exacta de ese fenómeno sobre la población vinculada a Querétaro.

---

*Este documento unifica el contenido de los 3 scripts originales
(`paso1`-`paso3`), sus 3 reportes y las 3 gráficas generadas en
`paso4_graficas.py`. Generado para servir como insumo único al elaborar el
reporte completo del proyecto.*
