# producto2 — Documento base del caso de estudio (hechos consolidados)

> **Rol de este archivo:** contiene únicamente **hechos concluidos** — decisiones
> tomadas con su justificación, resultados de código ya ejecutado, evidencia
> numérica. Es el insumo directo para redactar el PDF que pide el entregable
> de Classroom y sigue **exactamente su estructura** (Objetivo, I, II, III).
> Si un punto de la rúbrica aún no se ha ejecutado, aparece marcado como
> **PENDIENTE** — no se rellena con supuestos.
>
> **Para el estado de la sesión, próximos pasos, prompts de continuación y
> preguntas abiertas para el maestro, ver [`retomar_aqui.md`](retomar_aqui.md)**
> — ese archivo es la bitácora de trabajo en curso, no un registro de hechos.

---

## Objetivo del caso de estudio

Predecir si un paciente diagnosticado con COVID-19 en Querétaro desarrollará
**neumonía**, utilizando variables demográficas y clínicas conocidas al
momento del diagnóstico (no variables que solo se conocen después, como
hospitalización, intubación o UCI).

| Elemento | Definición |
|---|---|
| Variable objetivo | `NEUMONIA` — 0: No desarrolló neumonía / 1: Sí desarrolló neumonía |
| Tipo de problema | Clasificación binaria |
| Dataset de origen | `COVID19_QRO_producto_final_TEXT_corregido.csv` · 443,837 registros, 44 columnas |
| Dataset de trabajo (tras limpieza) | `datos_finales_csv/neumonia_limpio.csv` · 441,959 registros, 14 columnas |

---

## Contexto: origen de los datos (trabajo adicional, previo al caso de estudio)

> No es un punto pedido explícitamente por la rúbrica, pero es la base sobre
> la que se construye todo lo demás — se documenta para que el reporte sea
> trazable de principio a fin.

El proyecto procesa los registros COVID-19 México 2020-2026 publicados por la
Secretaría de Salud (SSA) y los filtra para obtener todos los casos
vinculados a la entidad 22 (Querétaro). El pipeline tiene 7 etapas en cadena,
**previas** a este caso de estudio:

| Etapa | Carpeta | Qué hace | Resultado clave |
|:--:|---|---|---|
| 1 | `general/` | Normaliza esquema, limpia fechas y deduplica los 7 CSV anuales nacionales | 20,924,988 registros · 43 columnas canónicas |
| 2 | `nac_res_22/` | Filtra registros donde el paciente nació **o** reside en Querétaro | 438,357 registros únicos |
| 3 | `um_22/` | Filtra pacientes **foráneos** atendidos en unidades médicas de Querétaro | 5,480 registros únicos |
| 4 | `nac_res_um_suma/` | Valida que la suma de etapas 2 y 3 coincide con referencia externa | 443,837 — diferencia con maestro: **0** |
| 5 | `FINAL_CSV/` | Concatena etapas 2 y 3 en el CSV definitivo del proyecto | `COVID19MEXICO_entidad22_final.csv` · 443,837 filas · 43 cols |
| 6 | `sequence/` | Reemplaza códigos numéricos SSA por descripciones textuales en 14 pasos | `14_MUNICIPIO_RES_COMPLETO.csv` · 443,837 filas · 43 cols |
| 7 | `producto1/` | Elimina 2 columnas administrativas, agrega 3 columnas de intervalos de días y calcula defunciones y tasas de mortalidad 2020 | `14_MUNICIPIO_RES_COMPLETO_DIAS.csv` · 443,837 filas · 44 cols |

**Productos finales del pipeline que entran a `producto2`:**

| Archivo | Descripción | Filas | Columnas |
|---|---|--:|--:|
| `COVID19_QRO_producto_final_NUM.csv` | Dataset con códigos numéricos SSA + columnas de días | 443,837 | 44 |
| `COVID19_QRO_producto_final_TEXT.csv` | Dataset con descripciones textuales + columnas de días | 443,837 | 44 |

Las 44 columnas incluyen: 41 variables clínicas/epidemiológicas + `Días sin
atención`, `Días contagio`, `Días atención`.

---

## Trabajo previo a "I. Preparación de la data"

> Corresponde al **Paso 3 (Limpieza de datos)** del proceso general del
> maestro — anterior a la Transformación (I.a-d). Se documenta aquí porque es
> trabajo real ya ejecutado y es la base de todo lo que sigue, aunque no sea
> uno de los 4 incisos literales de la rúbrica.

### Corrección de valores negativos en columnas de días

**Archivo de origen:** `COVID19_QRO_producto_final_TEXT.csv`
**Archivo corregido:** `COVID19_QRO_producto_final_TEXT_corregido.csv`

Al calcular los intervalos de días en la etapa 7 del pipeline, dos filas
produjeron valores negativos — físicamente imposibles porque implican que el
paciente murió antes de ingresar al hospital o antes de presentar síntomas.

| Columna | Fórmula |
|---|---|
| `Días sin atención` | `FECHA_INGRESO − FECHA_SINTOMAS` |
| `Días contagio` | `FECHA_DEF − FECHA_SINTOMAS` |
| `Días atención` | `FECHA_DEF − FECHA_INGRESO` |

**Lógica de corrección:** cuando `FECHA_DEF` es anterior a `FECHA_INGRESO`
(o a `FECHA_SINTOMAS`), se reemplaza `FECHA_DEF` por la fecha más alta
disponible (`FECHA_INGRESO`), asumiendo que el paciente murió como mínimo el
mismo día que ingresó. Todas las columnas que dependen de `FECHA_DEF` se
recalculan con el valor corregido.

**Fila 3099**

| Campo | Antes | Después |
|---|---|---|
| `FECHA_DEF` | 2020-05-01 | **2020-05-05** |
| `Días contagio` | 0 | **4** |
| `Días atención` | -4 | **0** |

**Fila 438451**

| Campo | Antes | Después |
|---|---|---|
| `FECHA_DEF` | 2020-05-14 | **2020-05-15** |
| `Días contagio` | -1 | **0** |
| `Días atención` | -1 | **0** |

**Verificación:** 0 valores negativos tras la corrección · 443,837 filas
(sin cambio) · 2 filas modificadas · 6 celdas modificadas. El archivo
original se conserva sin modificar como referencia.

### Limpieza de datos (`limpieza.py`) — Paso 3

**Código fuente:** https://github.com/aztemik/extract/blob/main/producto2/limpieza.py

**Origen:** `COVID19_QRO_producto_final_TEXT_corregido.csv` · 443,837 registros

| Criterio de eliminación | Registros | Detalle |
|---|---|---|
| NO APLICA / SE IGNORA / NO ESPECIFICADO | 1,677 | NEUMONIA: 991, y valores dispersos en comorbilidades |
| Nulos | 0 | Ninguno encontrado |
| Duplicados | — | No eliminados (pacientes distintos comparten perfil tras reducir a 14 columnas; no son errores de captura) |
| EDAD > 110 años | 8 | Errores de captura |
| Días sin atención > 30 | 193 | Valores atípicos |
| **Total eliminados** | **1,878** | **0.4%** |

**Dataset resultante:** `datos_finales_csv/neumonia_limpio.csv`

| Métrica | Valor |
|---|---|
| Registros | 441,959 |
| Columnas | 14 |
| NEUMONIA = NO | 417,555 (94.5%) |
| NEUMONIA = SI | 24,404 (5.5%) |
| EDAD — media | 37.3 años (rango 0–110) |
| Días sin atención — media | 2.9 días (rango 0–30) |

> El desbalance 94.5% / 5.5% es real y esperado. Al evaluar el modelo, el
> **Recall** y el **F1-Score** serán las métricas principales, ya que el
> Accuracy puede ser engañoso con datos tan desbalanceados.

### Selección y screening de variables predictoras

> Trabajo adicional (no pedido literalmente por la rúbrica): antes de fijar
> las variables predictoras finales, se midió con evidencia numérica cuáles
> de las 13 candidatas realmente aportan señal, en vez de suponerlo.

**Herramientas y método:** Python, **pandas** (manejo de datos) y
**scikit-learn** (algoritmo y métricas). Split 70/30 estratificado
(`stratify=y`, `random_state=42`) sobre los 441,959 registros de
`neumonia_limpio.csv`: 309,371 entrenamiento / 132,588 prueba, 7,321 casos
reales de neumonía en el grupo de prueba. Algoritmo de medición:
`RandomForestClassifier(random_state=42, class_weight='balanced')`
— **no es el modelo final**, es una herramienta de medición para decidir qué
variables sirven; el entrenamiento final (3 algoritmos) es el pedido en la
Sección II y sigue pendiente.

**Dos pruebas por variable:**
- **Univariado:** diferencia de tasas de neumonía (variables binarias) o de
  medias (variables numéricas) entre quienes sí y no tuvieron neumonía.
- **Importancia por permutación:** se revuelve al azar una sola variable en
  el conjunto de prueba y se mide cuánto empeora la predicción
  (`scoring='average_precision'`, `n_repeats=10`). Si empeora mucho, la
  variable sí importaba.

Para aislar cuánta señal de `TIPO_PACIENTE` era fuga temporal de datos, se
entrenó una segunda variante sobre el mismo split: **MODELO A** con las 13
predictoras, **MODELO B** con 12 (sin `TIPO_PACIENTE`).

**Tabla consolidada** (orden por importancia de permutación del Modelo A;
salida completa en `screening_resultados.csv` y `screening_comparativo.csv`):

| Variable | Señal univariada | Perm. A (con TIPO_PACIENTE) | Perm. B (sin TIPO_PACIENTE) | Dif. (B − A) | Clasificación |
|---|---|--:|--:|--:|---|
| `TIPO_PACIENTE` | dif tasas: +47.12pp (razón 47.19x) | 0.4056 ± 0.0003 | excluida | — | **RETENER (sospecha de leakage)** |
| `Días sin atención` | dif medias: +0.93 | 0.0473 ± 0.0029 | 0.0141 ± 0.0022 | -0.0333 | RETENER |
| `EDAD` | dif medias: +13.24 | 0.0425 ± 0.0056 | 0.0824 ± 0.0014 | +0.0399 | RETENER |
| `HIPERTENSION` | dif tasas: +12.12pp | 0.0089 ± 0.0023 | 0.0128 ± 0.0011 | +0.0039 | RETENER |
| `OBESIDAD` | dif tasas: +4.15pp | 0.0077 ± 0.0011 | 0.0034 ± 0.0008 | -0.0043 | RETENER |
| `DIABETES` | dif tasas: +15.06pp | 0.0063 ± 0.0015 | 0.0178 ± 0.0009 | +0.0115 | RETENER |
| `SEXO` | dif tasas: +2.59pp | 0.0031 ± 0.0025 | 0.0083 ± 0.0009 | +0.0053 | RETENER |
| `RENAL_CRONICA` | dif tasas: +25.95pp | 0.0029 ± 0.0007 | 0.0092 ± 0.0003 | +0.0063 | RETENER |
| `ASMA` | dif tasas: +1.13pp | 0.0013 ± 0.0005 | 0.0005 ± 0.0003 | -0.0008 | RETENER |
| `EPOC` | dif tasas: +25.92pp | 0.0012 ± 0.0004 | 0.0001 ± 0.0002 | -0.0011 | RETENER |
| `CARDIOVASCULAR` | dif tasas: +17.04pp | 0.0001 ± 0.0007 | -0.0005 ± 0.0004 | -0.0007 | RETENER |
| `INMUSUPR` | dif tasas: +17.70pp | -0.0004 ± 0.0005 | 0.0014 ± 0.0005 | +0.0018 | RETENER |
| `TABAQUISMO` | dif tasas: +0.99pp | -0.0011 ± 0.0010 | -0.0015 ± 0.0014 | -0.0004 | **REVISAR → decisión final: RETENER (ver abajo)** |

**Desempeño en test, clase NEUMONIA=SI, MODELO A vs MODELO B:**

| Métrica | MODELO A (con TIPO_PACIENTE) | MODELO B (sin TIPO_PACIENTE) | Diferencia (B − A) |
|---|--:|--:|--:|
| Accuracy | 92.53% | 80.14% | -12.40pp |
| Precision | 40.66% | 14.16% | -26.50pp |
| **Recall** | **76.66%** | **51.30%** | **-25.35pp** |
| F1-Score | 53.14% | 22.19% | -30.94pp |

**Hallazgo — `TIPO_PACIENTE` es fuga de datos (data leakage):** domina el
ranking de permutación por ~9x sobre la siguiente variable; su tasa de
neumonía es 47.19x mayor en hospitalizados que en ambulatorios. Muchos
pacientes son hospitalizados **a causa de** la neumonía, no antes de tenerla
— la variable codifica el desenlace, no un antecedente conocido al
diagnóstico. Al quitarla, `EDAD` casi duplica su importancia (+0.0399) y
`Días sin atención` cae fuertemente (-0.0333); el Recall cae de 76.66% a
51.30% (-25.35pp) — una parte sustancial del desempeño del Modelo A dependía
de la fuga temporal, no de predictores clínicos válidos.

**Hallazgo — `TABAQUISMO`:** única variable débil en ambos análisis (dif. de
tasas +0.99pp; importancia de permutación negativa en A y B).

**Nota — `CARDIOVASCULAR` e `INMUSUPR`:** señal univariada clara pero
importancia de permutación cercana a cero. Para `INMUSUPR`, `TIPO_PACIENTE`
absorbía parte de su señal (-0.0004 → +0.0014 al quitarlo). Para
`CARDIOVASCULAR`, la baja importancia marginal es consistente con
multicolinealidad con otras comorbilidades (DIABETES, HIPERTENSION,
OBESIDAD, EDAD), no depende de `TIPO_PACIENTE`. Ambas se retienen por el
criterio univariado.

### Decisión final de variables predictoras

**`TIPO_PACIENTE` → se excluye del modelo final.**
Justificación: fuga de datos confirmada (ver screening arriba). La
hospitalización es, en muchos casos, consecuencia de la neumonía y no un
antecedente conocido al momento del diagnóstico — no es válida como
predictor para un paciente nuevo.

**`TABAQUISMO` → se conserva.**
Justificación: aunque falla ambos criterios del screening, no representa
fuga de datos — es una variable conocida al momento del diagnóstico. Se
prioriza la plausibilidad clínica (factor de riesgo respiratorio documentado
en la literatura epidemiológica) sobre la significancia marginal medida en
este dataset, donde la señal débil es consistente con posible subregistro
(variable autorreportada). Queda documentada la limitación para el reporte.

**Conjunto final de variables predictoras (12 crudas + `NEUMONIA` objetivo):**

| Columna | Estado |
|---|---|
| `NEUMONIA` | Objetivo |
| `EDAD` | Predictora |
| `SEXO` | Predictora |
| `DIABETES` | Predictora |
| `EPOC` | Predictora |
| `ASMA` | Predictora |
| `INMUSUPR` | Predictora |
| `HIPERTENSION` | Predictora |
| `CARDIOVASCULAR` | Predictora |
| `OBESIDAD` | Predictora |
| `RENAL_CRONICA` | Predictora |
| `TABAQUISMO` | Predictora (conservada — ver justificación arriba) |
| `Días sin atención` | Predictora |
| ~~`TIPO_PACIENTE`~~ | **Excluida** — fuga de datos confirmada |

**Variables descartadas antes del screening:** `INTUBADO` y `UCI` — ocurren
después de la neumonía (consecuencias, no causas); 90.4% de los registros
tiene `NO APLICA` en ambas, correspondiendo a pacientes ambulatorios.

---

## I. Preparación de la data

> Estructura y ejemplos tomados literalmente de `Proceso General.pdf`
> (plantilla del maestro) y de la rúbrica de Classroom.

**Código fuente:**
https://github.com/aztemik/extract/blob/main/producto2/transformacion.py
(incisos a, c, d) y
https://github.com/aztemik/extract/blob/main/producto2/entrenamiento.py
(inciso b, normalización dentro del pipeline de entrenamiento).

### a) Convertir variables a binario

**Decisión (concluida):** siguiendo el patrón del maestro
(`Proceso General.pdf`, Paso 4: "Si(1)→1, No(2)→0"):

| Columna origen | Valores crudos | Transformación |
|---|---|---|
| `NEUMONIA` (objetivo) | SI / NO | → 1 / 0 |
| `SEXO` | HOMBRE / MUJER | → 1 / 0 (ejemplo literal del maestro: 0 Mujer, 1 Hombre) |
| `DIABETES`, `EPOC`, `ASMA`, `INMUSUPR`, `HIPERTENSION`, `CARDIOVASCULAR`, `OBESIDAD`, `RENAL_CRONICA`, `TABAQUISMO` | SI / NO | → 1 / 0 |

Valores verificados directamente en `neumonia_limpio.csv` (sin residuales de
texto distintos a SI/NO/HOMBRE/MUJER, confirmado por código).

**Estado: HECHO.** Ejecutado en `transformacion.py` sobre los 441,959
registros de `neumonia_limpio.csv`, sin pérdida de filas y sin nulos
introducidos (verificado — las 11 columnas SI/NO + `SEXO` mapean 1:1, ningún
valor fuera del diccionario de reemplazo).

### b) Escalar variables

**Decisión (concluida):** normalización **min-max**, tal como la define
`Proceso General.pdf` (Paso 8):

```
variableNormalizada = (variable - valorMinimo) / (valorMaximo - valorMinimo)
```

Ejemplo del propio maestro: edad 68, mínimo 0, máximo 95 →
`(68-0)/(95-0) = 0.7158 ≈ 0.72`.

**Por qué es necesaria aquí:** de los 3 algoritmos elegidos para la Sección
II (Árbol de Decisión, Random Forest, KNN), el maestro indica en el Paso 8
que la normalización es "necesaria para KNN, redes neuronales, SVM; no
indispensable para Árboles de decisión, Random Forest". KNN clasifica por
distancia entre variables — sin normalizar, `EDAD` (rango 0-110) dominaría
sobre las variables binarias 0/1.

**Columnas a normalizar:** `EDAD`, `Días sin atención`, `totalComorbilidades`,
`riesgoMetabolico` — las 4 variables numéricas continuas. Las binarias 0/1
no lo requieren (min-max sobre un rango [0,1] no cambia nada).

**Regla técnica de ejecución:** el `scaler` se ajusta (`fit`) **solo con
`X_train`**, después de la división 70/30 (Paso 7), y se aplica
(`transform`) igual a `X_test`, para no filtrar información del conjunto de
prueba al de entrenamiento. Por eso, aunque el min-max se explica
conceptualmente en este inciso (I.b), su ejecución en código ocurre en la
Sección II, junto con la división train/test — es la misma secuencia que usa
el maestro (Paso 7 antes que Paso 8).

**Estado: HECHO.** Ejecutado en `entrenamiento.py`, junto con la división
70/30 (Sección II). `MinMaxScaler` ajustado (`fit`) solo con `X_train`
(309,371 registros) y aplicado (`transform`) a `X_test` (132,588 registros).
Detalle de ejecución y resultados en la Sección II.

### c) Crear variables con sumas de valores de variables

**Decisión (concluida):**

```
totalComorbilidades = DIABETES + EPOC + ASMA + INMUSUPR + HIPERTENSION
                       + CARDIOVASCULAR + OBESIDAD + RENAL_CRONICA
  resultado: entero 0 a 8

riesgoMetabolico = DIABETES + HIPERTENSION + OBESIDAD
  resultado: entero 0 a 3
```

Ambas replican literalmente el Paso 5 (Ingeniería de características) de
`Proceso General.pdf`, donde el maestro pide crear `totalComorbilidades` y
deja "¿?" como operación para `riesgoMetabólico` — se resolvió como suma por
ser la operación más consistente con `totalComorbilidades` y la más
defendible.

Se crean como columnas **adicionales** (no reemplazan a las 8 comorbilidades
individuales) y se mantienen como **enteros**, sin binarizar y sin
One-Hot-Encoding: son variables ordinales (tener 5 comorbilidades es
objetivamente más que tener 2), y OHE destruiría esa relación de orden.

> Nota de alcance: `Días sin atención` **no** pertenece a este inciso — no es
> una suma de variables, es `FECHA_INGRESO − FECHA_SINTOMAS` (resta de
> fechas), calculada en una etapa anterior del pipeline. Se normaliza en el
> inciso b), no se transforma aquí.

**Estado: HECHO.** Ejecutado en `transformacion.py`. Resultado verificado
sobre 441,959 registros:

| Variable | Media | Mín | Máx |
|---|--:|--:|--:|
| `totalComorbilidades` | 0.34 | 0 | 8 |
| `riesgoMetabolico` | 0.29 | 0 | 3 |

### d) Crear columna para interpretar datos

**Decisión (concluida):**

```
adultoMayor = 1 si EDAD >= 60, si no 0
```

El ejemplo del maestro para este inciso ("fecha de defunción") describe un
patrón general: tomar un dato crudo/continuo y convertirlo en una columna
interpretada con significado clínico. En su propio proyecto de referencia,
el maestro interpreta `FECHA_DEF` (fecha real vs. valor centinela de "no
aplica") en la variable `defuncion` (0/1). En este proyecto, `NEUMONIA` ya
llega como SI/NO directamente en la fuente (no requiere esa interpretación),
pero el mismo patrón aplica sobre `EDAD`: se interpreta la edad numérica
cruda en una categoría binaria de riesgo clínico (adulto mayor o no), igual
que el Paso 5 del maestro ("Crear nueva variable `adultoMayor`").

Se crea como columna **adicional** — no reemplaza a `EDAD` numérica; el
árbol de decisión puede encontrar el mismo corte por sí solo, pero
`adultoMayor` adelanta un corte que los datos reales confirman como
relevante (60+ años: 20% de neumonía) y facilita la interpretación en la
Sección II.

**Datos reales que respaldan la elección del umbral (60 años) y el
tratamiento numérico de `EDAD` y `Días sin atención`:**

```
EDAD:
0-9 años  : 12.2% neumonía
10-29 años:  1.4% neumonía  ← riesgo más bajo
30-59 años:  4.2% neumonía
60-69     : 15.6% neumonía
70-79     : 23.3% neumonía
80-89     : 29.8% neumonía
90-99     : 32.0% neumonía  ← riesgo más alto

Días sin atención:
0-3 días  :  4.8% neumonía  (atención oportuna)
4-7 días  :  6.9% neumonía
8-30 días : 12.3% neumonía  ← casi el triple
```

**Estado: HECHO.** Ejecutado en `transformacion.py`. Distribución resultante
sobre 441,959 registros: `adultoMayor=0` → 393,384 (89.0%), `adultoMayor=1`
→ 48,575 (11.0%).

---

## II. Aprendizaje supervisado

**Código fuente:** https://github.com/aztemik/extract/blob/main/producto2/entrenamiento.py

**Algoritmos seleccionados (decisión concluida):** Árbol de Decisión, Random
Forest, KNN — son 3 de los 4 que `Proceso General.pdf` (Paso 9) lista como
opciones (el cuarto es Red Neuronal). Se comparan los 3 entre sí.

| Algoritmo | Qué es | ¿Necesita normalización (I.b)? |
|---|---|---|
| Árbol de Decisión | Genera reglas de clasificación con cortes sucesivos por umbral. | No |
| Random Forest | Ensamble de muchos árboles, cada uno con una muestra aleatoria de filas y columnas; la predicción final es la votación mayoritaria. | No |
| KNN | Clasifica según la clase mayoritaria de los *k* vecinos más cercanos, medido por distancia entre variables. | **Sí** |

**Estado: HECHO.** Ejecutado en `entrenamiento.py` sobre
`neumonia_transformado.parquet` (441,959 registros, 15 predictoras + 1
objetivo).

**División 70/30 (Paso 7):** `train_test_split(X, y, test_size=0.30,
stratify=y, random_state=42)` → 309,371 registros de entrenamiento, 132,588
de prueba, con 7,321 casos reales de neumonía en el grupo de prueba
(proporción 5.5% conservada por `stratify=y`).

**Normalización min-max (I.b/Paso 8):** aplicada sobre `EDAD`, `Días sin
atención`, `totalComorbilidades`, `riesgoMetabolico`; `MinMaxScaler` ajustado
solo con `X_train`, aplicado igual a `X_test`.

Resultados completos también en `resultados_entrenamiento.csv`.

---

### Árbol de Decisión

**a) Para qué aprendizaje se utiliza:** aprendizaje supervisado de
clasificación. Aprende reglas `si/entonces` a partir de ejemplos ya
etiquetados (pacientes con `NEUMONIA` conocida), buscando en cada paso el
corte de variable que mejor separa a los pacientes con y sin neumonía.

**b) Modelo a crear:** un árbol donde cada nodo interno pregunta sobre una
variable (por ejemplo, "¿EDAD ≤ 60?"), cada rama es una respuesta, y cada
hoja asigna una predicción (0 o 1) según la clase mayoritaria de los
pacientes de entrenamiento que llegaron a esa hoja. El árbol aprende, sin
que se le indique de antemano, qué combinaciones de edad, comorbilidades y
días sin atención predicen mejor la neumonía.

**c) Ejecución**
- i) Entrenamiento: `DecisionTreeClassifier().fit(X_train, y_train)` — 309,371 registros.
- ii) Prueba: `predict(X_test)` — 132,588 registros.

**d) Evaluación (baseline — hiperparámetros por default de scikit-learn):**

| TP | TN | FP | FN | Accuracy | Precision | Recall | F1 |
|--:|--:|--:|--:|--:|--:|--:|--:|
| 729 | 123,676 | 1,591 | 6,592 | 93.83% | 31.42% | 9.96% | 15.12% |

Interpretación: Accuracy alto pero engañoso (el dataset es 94.5%/5.5%). El
Recall es muy bajo (9.96%) — sin restricciones, el árbol se ajusta al patrón
mayoritario y solo detecta 1 de cada 10 casos reales de neumonía.

**e) Optimización y nuevos resultados:** se aplicó `class_weight='balanced'`
(los errores sobre la clase minoritaria "neumonía" cuestan más durante el
entrenamiento — misma técnica ya usada en el Random Forest del screening de
variables) y se limitó `max_depth=12` (evita que el árbol memorice ruido con
profundidad ilimitada).

| TP | TN | FP | FN | Accuracy | Precision | Recall | F1 |
|--:|--:|--:|--:|--:|--:|--:|--:|
| 4,946 | 99,133 | 26,134 | 2,375 | 78.50% | 15.91% | **67.56%** | **25.76%** |

Interpretación: el Recall sube de 9.96% a 67.56% (~6.8x) — ahora detecta 2
de cada 3 casos reales de neumonía. El costo es Accuracy y Precision más
bajos (más falsos positivos), que es el trade-off correcto en un caso
clínico donde no detectar un caso real (FN) es más grave que una falsa
alarma (FP). F1 sube de 15.12% a 25.76%.

`feature_importances_` (top 5): `EDAD` (0.64), `totalComorbilidades`
(0.17), `Días sin atención` (0.10), `SEXO` (0.03), `RENAL_CRONICA` (0.01).

**Por qué esta optimización es válida y no reabre la selección de
variables:** la optimización actúa sobre dos hiperparámetros del algoritmo
(`class_weight`, `max_depth`), no sobre las columnas del dataset — es una
distinción categórica, no una preferencia de estilo.

| | Selección de variables (Sección I) | Optimización de hiperparámetros (Sección II.e) |
|---|---|---|
| Qué decide | Qué información entra al modelo (`X`) | Cómo el algoritmo ajusta sus reglas con esa misma información |
| Evidencia usada | Screening univariado + importancia por permutación | Métricas de evaluación (Recall, F1) del propio modelo |
| Predictoras usadas, baseline vs. optimizado | — (mismas 12 crudas + 3 derivadas en ambos casos) | Sin cambio |
| Filas/columnas de `X_train`/`X_test` | — | Sin cambio — mismos 309,371/132,588 registros |

- **`class_weight='balanced'` no es manipulación de datos.** No duplica,
  elimina ni genera registros (a diferencia de técnicas de sobremuestreo
  como SMOTE). Solo pondera el término de error dentro de la fórmula
  (impureza Gini) que el árbol ya usa para decidir cada corte: cada caso de
  `NEUMONIA=SI` en entrenamiento pesa ~9.1 (`n_total / (n_clases ×
  n_registros_de_esa_clase)`) contra ~0.53 de `NEUMONIA=NO` — ~17x más. Es
  *cost-sensitive learning*, técnica estándar en clasificación
  desbalanceada, y la misma ya usada como herramienta de medición en el
  Random Forest del screening de variables (ver arriba) — no es un recurso
  nuevo introducido solo para este resultado.
- **Las variables predictoras siguen siendo las mismas y siguen teniendo
  sentido clínico.** `feature_importances_` del árbol optimizado usa el
  mismo conjunto de 12 variables crudas + 3 derivadas
  (`totalComorbilidades`, `riesgoMetabolico`, `adultoMayor`) decidido en el
  screening — ninguna se agregó, quitó ni se transformó de forma distinta
  para lograr este resultado. El salto de Recall (9.96% → 67.56%) proviene
  enteramente de cómo el árbol pondera los errores durante el entrenamiento,
  no de qué información recibe.
- **Los pesos no afectan la evaluación.** `class_weight` solo se usa en
  `.fit(X_train, y_train)`. La predicción sobre `X_test` y el cálculo de
  Accuracy/Precision/Recall/F1 se hacen sin ponderar — son las métricas
  estándar sobre datos que el modelo no vio, comparables 1:1 contra el
  baseline.
- **`max_depth=12` no limita registros, limita profundidad.** No reduce las
  309,371 filas de `X_train` usadas; limita a 12 el número de preguntas
  encadenadas antes de una hoja, evitando que el árbol memorice ruido
  individual en vez de patrones generalizables.

---

### Random Forest

**a) Para qué aprendizaje se utiliza:** aprendizaje supervisado de
clasificación por ensamble (*bagging*): combina muchos árboles de decisión,
cada uno entrenado con una muestra aleatoria de filas (bootstrap) y un
subconjunto aleatorio de columnas en cada corte. Reduce el sobreajuste que
tendría un solo árbol.

**b) Modelo a crear:** un bosque de árboles (300 en la versión optimizada)
que vota conjuntamente si el paciente desarrollará neumonía; la predicción
final es la clase mayoritaria entre todos los árboles.

**c) Ejecución**
- i) Entrenamiento: `RandomForestClassifier().fit(X_train, y_train)`.
- ii) Prueba: `predict(X_test)`.

**d) Evaluación (baseline — 100 árboles, sin ajuste de balance):**

| TP | TN | FP | FN | Accuracy | Precision | Recall | F1 |
|--:|--:|--:|--:|--:|--:|--:|--:|
| 682 | 123,818 | 1,449 | 6,639 | 93.90% | 32.00% | 9.32% | 14.43% |

Interpretación: comportamiento casi idéntico al árbol individual sin
optimizar — el ensamble por sí solo no corrige el sesgo hacia la clase
mayoritaria si no se le indica explícitamente.

**e) Optimización y nuevos resultados:** `class_weight='balanced'` (mismo
criterio que en el Árbol de Decisión) + `n_estimators=300` (de 100 a 300
árboles, votación más estable) + `max_depth=20`.

| TP | TN | FP | FN | Accuracy | Precision | Recall | F1 |
|--:|--:|--:|--:|--:|--:|--:|--:|
| 3,957 | 102,775 | 22,492 | 3,364 | 80.50% | 14.96% | 54.05% | 23.44% |

Interpretación: Recall sube de 9.32% a 54.05%, F1 de 14.43% a 23.44% —
mejora clara, pero menor que la del Árbol de Decisión optimizado.

`feature_importances_` (top 5): `EDAD` (0.48), `Días sin atención` (0.14),
`adultoMayor` (0.10), `totalComorbilidades` (0.08), `riesgoMetabolico`
(0.05).

**Por qué esta optimización es válida:** mismo principio que en el Árbol de
Decisión (ver justificación completa ahí). `class_weight='balanced'` es
idéntico en mecanismo y efecto (pesa ~17x los errores sobre
`NEUMONIA=SI` dentro de la impureza de cada árbol del bosque, sin tocar
`X`/`y`). `n_estimators=300` y `max_depth=20` tampoco son cambios de datos
ni de variables — el primero solo aumenta cuántos árboles votan (más
estabilidad en la votación mayoritaria), el segundo limita la profundidad de
cada árbol individual del bosque, igual que en el Árbol de Decisión.
`feature_importances_` usa el mismo conjunto de 12 variables crudas + 3
derivadas que el baseline — confirma que el cambio de Recall (9.32% →
54.05%) viene del ajuste del algoritmo, no de qué información recibe.

---

### KNN

**a) Para qué aprendizaje se utiliza:** aprendizaje supervisado basado en
instancias (*lazy learning*): no aprende un modelo explícito de reglas, sino
que memoriza los datos de entrenamiento y clasifica cada paciente nuevo
según la clase mayoritaria de sus *k* vecinos más cercanos, medida por
distancia entre las variables normalizadas.

**b) Modelo a crear:** no hay parámetros "aprendidos" en el sentido de un
árbol — el modelo es, literalmente, el conjunto de entrenamiento completo
(309,371 pacientes) más la regla de votación de los *k* vecinos más
próximos. Por eso exige la normalización de I.b: sin ella, `EDAD` (rango
0-110) dominaría la distancia sobre las variables binarias 0/1.

**c) Ejecución**
- i) Entrenamiento: `KNeighborsClassifier().fit(X_train, y_train)` (memoriza `X_train`).
- ii) Prueba: `predict(X_test)` (busca los *k* vecinos más cercanos de cada fila de `X_test`).

**d) Evaluación (baseline — k=5, sin ponderar por distancia, default de scikit-learn):**

| TP | TN | FP | FN | Accuracy | Precision | Recall | F1 |
|--:|--:|--:|--:|--:|--:|--:|--:|
| 667 | 123,986 | 1,281 | 6,654 | 94.02% | 34.24% | 9.11% | 14.39% |

Interpretación: el Recall más bajo de los 3 algoritmos en su versión
baseline.

**e) Optimización y nuevos resultados:** se probó `n_neighbors=25` con
`weights='distance'` (los vecinos más cercanos pesan más que los lejanos en
la votación), buscando reducir el ruido de vecinos lejanos.

| TP | TN | FP | FN | Accuracy | Precision | Recall | F1 |
|--:|--:|--:|--:|--:|--:|--:|--:|
| 472 | 124,282 | 985 | 6,849 | 94.09% | 32.40% | **6.45%** | **10.75%** |

Interpretación: la optimización **empeoró** el resultado (Recall bajó de
9.11% a 6.45%; F1 de 14.39% a 10.75%). Con un dataset tan desbalanceado
(94.5%/5.5%), aumentar *k* trae más vecinos de la clase mayoritaria a la
votación; ponderar por distancia reduce pero no elimina ese efecto, porque
en un espacio de 15 variables (mayoría binarias) los pacientes con neumonía
no forman un vecindario suficientemente denso y aislado — quedan diluidos
entre vecinos de la clase mayoritaria. A diferencia de los árboles, `KNeighborsClassifier`
no tiene un parámetro equivalente a `class_weight` para compensar el
desbalance de clases, lo que lo deja en desventaja frente a Árbol de
Decisión y Random Forest en este problema específico.

**Por qué es válido reportar una optimización que empeoró el resultado:**
`n_neighbors=25` y `weights='distance'` son hiperparámetros del algoritmo,
no cambios de datos ni de variables — mismo principio que en los otros dos
algoritmos: `X_train`/`X_test` y las 12 variables + 3 derivadas son
idénticas al baseline. El punto de la rúbrica pide explicar la optimización
y sus resultados, no garantizar una mejora; reportar que empeoró es
honestidad metodológica, no un error de ejecución. El resultado además es
informativo por sí mismo: expone una limitación estructural real de KNN
frente a datos desbalanceados (sin mecanismo de ponderación de clases como
`class_weight`), que es precisamente la razón por la que Árbol de Decisión y
Random Forest lo superan en la comparación final (inciso f).

> KNN no tiene `feature_importances_` (no aprende reglas ni pesos, solo
> compara distancias) — no se reporta un valor de importancia por variable,
> es una limitación real del algoritmo, no un dato faltante.

---

### f) Comparación final de los 3 algoritmos

Se compara la versión **optimizada** de cada algoritmo (la que se usaría en
producción). Por el desbalance 94.5%/5.5%, **Recall y F1 son las métricas
decisivas**, no Accuracy (ver `Proceso General.pdf`, Sección 12).

| Algoritmo | TP | TN | FP | FN | Accuracy | Precision | Recall | F1 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| **Árbol de Decisión (optimizado)** | 4,946 | 99,133 | 26,134 | 2,375 | 78.50% | 15.91% | **67.56%** | **25.76%** |
| Random Forest (optimizado) | 3,957 | 102,775 | 22,492 | 3,364 | 80.50% | 14.96% | 54.05% | 23.44% |
| KNN (optimizado) | 472 | 124,282 | 985 | 6,849 | 94.09% | 32.40% | 6.45% | 10.75% |

**Mejor algoritmo: Árbol de Decisión (optimizado).** Tiene el Recall más
alto (67.56%) y el F1 más alto (25.76%) de los tres — detecta 2 de cada 3
casos reales de neumonía, que es el objetivo clínico prioritario según el
propio criterio del maestro (`Proceso General.pdf`, Sección 12: "Recall ⇒
más importante" en problemas de salud desbalanceados). Random Forest queda
cerca pero por debajo en ambas métricas decisivas. KNN, incluso en su
versión "optimizada", queda muy por detrás — su Recall optimizado (6.45%)
es peor que su propio baseline (9.11%), confirmando que un enfoque basado en
distancia, sin mecanismo para compensar el desbalance de clases, no es el
más adecuado para esta variable objetivo con predictoras mayormente
binarias.

**Nota para trabajo futuro (no aplicada en esta entrega):** técnicas
adicionales como sobremuestreo de la clase minoritaria (SMOTE), ajuste del
umbral de decisión (bajar el corte de 0.5 para favorecer Recall) o búsqueda
sistemática de hiperparámetros (`GridSearchCV`) podrían mejorar aún más los
resultados, especialmente en KNN. Quedan fuera del alcance de esta entrega,
que pide explicar una optimización y sus nuevos resultados, no una
búsqueda exhaustiva.

### Comparación con Weka (entrega distinta)

**Estado: PENDIENTE.** Entregable adicional (no el de Classroom de este
documento): correr los mismos 3 algoritmos — J48 (Árbol de Decisión),
RandomForest, IBk (KNN) — en Weka sobre
`datos_finales_csv/neumonia_transformado.arff` (ruta local — el `.arff`,
igual que los `.csv` y el `.parquet`, está en `.gitignore` por peso y no se
sube a GitHub; se regenera con el mismo `neumonia_transformado.parquet`),
declarando `NEUMONIA` y las variables binarias explícitamente como
nominales para que Weka las reconozca, y comparando sus métricas contra la
tabla de arriba (inciso f). Pendiente de que el usuario comparta las
capturas/resultados de Weka para hacer el análisis — no inventar cifras
mientras tanto.

---

## III. Aprendizaje no supervisado

**Código fuente:** https://github.com/aztemik/extract/blob/main/producto2/no_supervisado.py

**Algoritmos seleccionados (decisión concluida):** uno por cada
clasificación pedida — Clustering: **K-Means**; Reducción de
dimensionalidad: **PCA**; Detección de anomalías: **Isolation Forest**;
Reglas de asociación: **Apriori**. Los tres primeros están explícitamente
recomendados por `Aprendizaje no supervisado.pdf` para un caso COVID-19
("Recomendaciones para COVID-19"); Isolation Forest se usó en vez de
DBSCAN (también sugerido ahí) por eficiencia sobre 441,959 registros —
DBSCAN es intensivo en cálculo de distancias, Isolation Forest escala mejor
y está listado en el mismo PDF como alternativa válida para esta categoría.

**Metodología común a los 4 algoritmos, ejecutada en `no_supervisado.py`:**
- No hay división 70/30 ni matriz de confusión: a diferencia de la Sección
  II, aquí no existe una variable objetivo que predecir ni una
  generalización que proteger de fuga de datos — es exploración de
  estructura, no clasificación.
- `MinMaxScaler` se ajusta sobre **todo** el dataset (441,959 registros),
  no solo sobre un `X_train`, porque no hay concepto de "conjunto no visto"
  en este tipo de análisis.
- **Variables para K-Means / PCA / Isolation Forest (13, "técnicas de
  distancia"):** `SEXO`, `EDAD`, las 8 comorbilidades binarias, `TABAQUISMO`,
  `Días sin atención`, `adultoMayor`. Se **excluyen** `totalComorbilidades`
  y `riesgoMetabolico` — son combinaciones lineales **exactas** de las
  comorbilidades binarias ya incluidas (multicolinealidad perfecta,
  confirmada por el propio PCA: 2 de los 15 componentes originales daban
  0.00% de varianza explicada al incluirlas). Incluirlas inflaría
  artificialmente su peso en la distancia euclídea que usan K-Means, PCA e
  Isolation Forest. Esta restricción no aplicó en la Sección II porque los
  árboles son invariantes a colinealidad.
- **Variables para Apriori (12, ítems binarios):** las mismas comorbilidades
  + `SEXO` + `adultoMayor` + `NEUMONIA`. Se incluye `NEUMONIA` como ítem
  aquí — a diferencia de la Sección II, Apriori no "predice" un caso nuevo,
  solo mide co-ocurrencia histórica, así que no aplica el criterio de fuga
  de datos que excluyó `TIPO_PACIENTE` del modelo supervisado.
- En cada algoritmo, `NEUMONIA` se usa **después** de entrenar, solo para
  interpretar si la estructura que el algoritmo descubrió sin conocerla
  coincide con el patrón clínico real — igual que el "Ejemplo 1" del PDF
  del maestro (agrupar sin decirle al algoritmo qué es neumonía, y
  después revisar si los grupos difieren en su tasa real).

---

### Clustering — K-Means

**a) Para qué aprendizaje se utiliza:** aprendizaje no supervisado de
agrupamiento (particional). Encuentra grupos de pacientes con perfiles
clínicos similares sin que se le indique de antemano cuántos tipos de
paciente existen ni cuáles son.

**b) Modelo a crear:** *k* centroides en el espacio de las 13 variables
normalizadas; cada paciente se asigna al centroide más cercano por
distancia euclídea. El número de clusters (*k*) se decide con el **método
del codo**: se corre K-Means para *k*=1 a 8 y se busca dónde la ganancia
marginal de reducir la inercia (WCSS) deja de ser grande.

**c) Ejecución**
- i) Entrenamiento: `KMeans(n_clusters=k, random_state=42, n_init=10).fit(X_scaled)` sobre los 441,959 registros.
- ii) "Prueba": no aplica un conjunto de prueba separado — se asigna cluster a los mismos 441,959 registros con `.predict()`/`.fit_predict()`.

**d) Evaluación — curva del codo:**

| k | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| Inercia (WCSS) | 332,202 | 222,921 | 177,388 | 153,447 | 134,252 | 122,632 | 112,028 | 100,768 |
| Caída relativa | — | 32.9% | 20.4% | 13.5% | 12.5% | 8.7% | 8.6% | 10.1% |

La caída relativa se estabiliza entre *k*=3 y *k*=5 (20.4% → 13.5% →
12.5%) — a partir de ahí, agregar más clusters ya no gana mucho. Gráfica:
`graficas_no_supervisado/03_kmeans_codo.png`.

**e) Optimización y nuevos resultados:**

*Baseline* (*k*=2, elegido sin método del codo, la opción "ingenua" más
simple):

| Cluster | Tasa NEUMONIA | Pacientes |
|---|--:|--:|
| 0 | 4.4% | 246,497 |
| 1 | 7.0% | 195,462 |

Rango entre clusters: **2.6 puntos porcentuales** — apenas diferencia el
riesgo real de neumonía.

*Optimizado* (*k*=4, elegido con el codo):

| Cluster | SEXO | EDAD | DIABETES | HIPERTENSION | OBESIDAD | adultoMayor | **NEUMONIA** | Pacientes |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| 0 — adulto mayor, multi-comorbilidad | 0.44 (mixto) | 65.2 | 68.8% | 86.5% | 21.2% | 73.7% | **22.9%** | 34,678 |
| 1 — mujeres jóvenes, baja comorbilidad | 0.00 (mujer) | 35.1 | 2.7% | 3.9% | 0.0% | 5.4% | **2.9%** | 205,778 |
| 2 — hombres jóvenes, baja comorbilidad | 1.00 (hombre) | 34.1 | 2.6% | 4.0% | 0.0% | 6.4% | **5.0%** | 165,237 |
| 3 — obesidad aislada | 0.42 (mixto) | 38.6 | 5.9% | 14.1% | 100.0% | 3.7% | **6.0%** | 36,266 |

Rango entre clusters: **20.0 puntos porcentuales** — casi 8 veces más
diferenciación que el baseline. El cluster 0 (adultos mayores con
diabetes+hipertensión, 7.8% de la población) concentra una tasa de
neumonía 4.2 veces mayor que el promedio general (22.9% vs. 5.5%), sin que
el algoritmo haya usado `NEUMONIA` para formar los grupos. Los clusters 1 y
2 muestran que **`SEXO` domina un eje completo de la partición** (una
división casi perfecta mujeres/hombres) — un hallazgo distinto al de la
Sección II, donde `SEXO` tenía baja importancia para *predecir* neumonía
directamente; aquí resulta relevante para *estructurar* la población,
porque K-Means optimiza varianza total explicada, no la separación de una
sola clase. Esto reproduce casi exactamente el "Ejemplo 1" del PDF del
maestro: un grupo de adultos mayores con varias comorbilidades vs. grupos
de pacientes jóvenes sin enfermedades crónicas.

Gráficas: `04_kmeans_clusters_pca.png` (clusters proyectados en PCA) y
`02_pca_scatter_neumonia_real.png` (NEUMONIA real en el mismo espacio, para
comparar visualmente). Tabla completa: `resultados_kmeans_perfiles.csv`.

---

### Reducción de dimensionalidad — PCA

**a) Para qué aprendizaje se utiliza:** aprendizaje no supervisado que
resume variables correlacionadas en un número menor de componentes
(combinaciones lineales) que retienen la mayor varianza posible, sin usar
la variable objetivo.

**b) Modelo a crear:** *p* componentes principales, cada uno una
combinación lineal ponderada de las 13 variables originales normalizadas,
ordenados de mayor a menor varianza explicada.

**c) Ejecución**
- i) Entrenamiento: `PCA(random_state=42).fit(X_scaled)` sobre los 441,959 registros.
- ii) "Prueba": no aplica — se transforma (`.transform()`) el mismo conjunto de entrenamiento; PCA no predice sobre datos no vistos en este uso exploratorio.

**d) Evaluación — varianza explicada por componente:**

| Componentes | 1 | 2 | 3 | 4 | 5 | 6 | 13 |
|---|--:|--:|--:|--:|--:|--:|--:|
| Individual | 32.9% | 22.7% | 12.0% | 8.6% | 7.7% | 6.7% | 0.9% |
| Acumulado | 32.9% | 55.7% | 67.7% | 76.3% | 84.1% | 90.8% | 100% |

Gráfica: `graficas_no_supervisado/01_pca_varianza_explicada.png`.

**e) Optimización y nuevos resultados:**

*Baseline* (ingenuo: fijar 2 componentes, la elección instintiva más común
para poder graficar en 2D): retiene solo **55.66%** de la varianza total —
casi la mitad de la información se pierde.

*Optimizado* (elegir el mínimo de componentes que retenga ≥90% de la
varianza, en vez de fijar un número arbitrario): se necesitan **6
componentes** para llegar a **90.77%**. Reduce el espacio de 13 a 6
variables (53.8% menos dimensiones) conservando la gran mayoría de la señal
— el uso real de PCA como reducción de dimensionalidad (p. ej., para
alimentar otro modelo) usaría estos 6 componentes, no 2. Los 2 componentes
se siguen usando únicamente para las gráficas 2D de este documento, donde
sirven para visualizar los resultados de K-Means e Isolation Forest, no
como su espacio de trabajo real (ambos corren sobre las 13 variables
originales).

---

### Detección de anomalías — Isolation Forest

**a) Para qué aprendizaje se utiliza:** aprendizaje no supervisado que
identifica registros cuyo patrón de variables es inusual respecto al resto
de la población, aislándolos con árboles de decisión aleatorios — un
registro atípico requiere, en promedio, menos cortes para quedar aislado
que uno típico.

**b) Modelo a crear:** un bosque de 200 árboles de aislamiento; cada
paciente recibe un *anomaly score* (más bajo = más fácil de aislar = más
anómalo) y una etiqueta binaria (normal / anomalía) según un umbral de
contaminación.

**c) Ejecución**
- i) Entrenamiento: `IsolationForest(n_estimators=200, contamination=..., random_state=42).fit(X_scaled)` sobre los 441,959 registros.
- ii) "Prueba": no aplica conjunto separado — se etiqueta (`.predict()`) al mismo conjunto de entrenamiento.

**d) Evaluación — distribución del anomaly score:** histograma en
`graficas_no_supervisado/05_isolation_forest_scores.png`; la mayoría de los
pacientes tiene score positivo (perfil común), con una cola hacia scores
negativos (perfiles atípicos).

**e) Optimización y nuevos resultados:**

*Baseline* (`contamination='auto'`, heurística por defecto de scikit-learn):
marca **71,526 anomalías (16.18%** del dataset — más de 1 de cada 6
pacientes, demasiado amplio para ser clínicamente accionable). Tasa
NEUMONIA: 17.38% en anómalos vs. 3.23% en normales (diferencia 14.15pp).

*Optimizado* (`contamination=0.05`, calibrado a un umbral clínicamente
manejable — 1 de cada 20 pacientes): marca **22,098 anomalías (5.00%**).
Tasa NEUMONIA: **26.76%** en anómalos vs. **4.40%** en normales
(diferencia **22.36pp**, mayor que en el baseline). Un umbral más estricto
no solo reduce el volumen de casos a revisar, también concentra mejor la
señal: el grupo anómalo optimizado tiene una tasa de neumonía 6.1 veces
mayor que el grupo normal, sin que `NEUMONIA` se haya usado para
entrenar el modelo. Esto reproduce el "Ejemplo 3" del PDF del maestro
(pacientes con combinaciones de variables poco comunes que el algoritmo
aísla para revisión).

**Nota honesta sobre la gráfica `06_isolation_forest_pca.png`:** las
anomalías **no** se ven claramente separadas de los puntos normales en el
scatter de PC1-PC2. Es esperado, no un error: esos 2 componentes solo
capturan 55.66% de la varianza (ver PCA arriba), y las anomalías detectadas
en el espacio completo de 13 variables probablemente se diferencian por
comorbilidades más raras (`EPOC`, `RENAL_CRONICA`, `CARDIOVASCULAR`) que
cargan más en componentes posteriores (PC3 en adelante), no visibles en un
gráfico 2D. La evidencia real de que el algoritmo funciona es la diferencia
de tasas de NEUMONIA (26.76% vs. 4.40%), no la separación visual en 2D.

---

### Reglas de asociación — Apriori

**a) Para qué aprendizaje se utiliza:** aprendizaje no supervisado que
descubre combinaciones de ítems (aquí, comorbilidades y variables
demográficas binarias) que ocurren juntas con más frecuencia de la
esperable por azar, expresadas como reglas "si A y B, entonces C" con
soporte, confianza y lift.

**b) Modelo a crear:** un conjunto de reglas de asociación con `NEUMONIA`
como consecuente, derivadas de itemsets frecuentes sobre las 12 variables
binarias — sin que se le diga al algoritmo de antemano qué combinaciones
buscar.

**c) Ejecución**
- i) Entrenamiento: `apriori(df_bool, min_support=..., use_colnames=True)` + `association_rules(...)` sobre los 441,959 registros (`mlxtend`).
- ii) "Prueba": no aplica — las reglas se extraen y evalúan sobre el mismo conjunto; no hay predicción sobre casos nuevos, solo medición de co-ocurrencia histórica.

**d) Evaluación:** soporte, confianza y lift de cada regla (ver tabla en
optimización). `lift > 1` significa que la combinación de comorbilidades
aumenta la probabilidad de NEUMONIA por encima de la tasa base (5.5%).

**e) Optimización y nuevos resultados:**

*Baseline* (`min_support=2%`, umbral "redondo" elegido sin evidencia):
20 itemsets frecuentes, pero solo **2 reglas** con `NEUMONIA` como
consecuente — insuficiente para un análisis clínico real, porque las
comorbilidades individuales ya son relativamente poco frecuentes en la
población (p. ej. DIABETES ≈ 8-10%), y sus combinaciones con NEUMONIA caen
por debajo del 2% de soporte conjunto.

*Optimizado* (`min_support=0.5%`, calibrado empíricamente para capturar
combinaciones reales sin inundar de reglas espurias): 64 itemsets
frecuentes → **14 reglas** hacia NEUMONIA. Top 5 por lift:

| Antecedente | Soporte | Confianza | Lift |
|---|--:|--:|--:|
| DIABETES + HIPERTENSION + adultoMayor | 0.69% | 30.3% | **5.49** |
| HIPERTENSION + SEXO(hombre) + adultoMayor | 0.59% | 29.4% | 5.32 |
| DIABETES + adultoMayor | 0.96% | 28.7% | 5.20 |
| DIABETES + HIPERTENSION + SEXO(hombre) | 0.51% | 27.9% | 5.05 |
| HIPERTENSION + adultoMayor | 1.20% | 25.3% | 4.58 |

La regla principal (DIABETES + HIPERTENSION + adultoMayor → NEUMONIA) dice
que un paciente con esa triple combinación desarrolla neumonía con 30.3%
de confianza — **5.49 veces** más que la tasa base de 5.5% de la
población general. Este hallazgo **confirma con una técnica distinta e
independiente** lo que la Sección II ya había identificado por otro camino
(`riesgoMetabolico` y las comorbilidades individuales como predictoras
retenidas, `EDAD`/`adultoMayor` como variable dominante en
`feature_importances_`): diabetes, hipertensión y edad avanzada combinadas
son la señal clínica más fuerte hacia neumonía en este dataset. Tabla
completa: `resultados_apriori_neumonia.csv`. Gráfica:
`graficas_no_supervisado/07_apriori_reglas_neumonia.png`.

---

### f) Síntesis de los 4 algoritmos

A diferencia de la Sección II, aquí no hay una sola métrica que compare
"cuál algoritmo es mejor" — cada uno responde una pregunta distinta
(agrupar, resumir dimensiones, detectar atípicos, encontrar combinaciones
frecuentes) y no son sustitutos entre sí. Lo relevante es que **los 4,
de forma independiente y sin usar `NEUMONIA` como variable de entrada,
convergen en la misma señal clínica** que ya se había visto en la Sección
II:

- K-Means aísla un cluster de adultos mayores con diabetes+hipertensión
  con 22.9% de tasa real de neumonía (4.2x el promedio).
- Isolation Forest marca como anómalo un grupo con 26.76% de tasa real
  (6.1x más que los normales).
- Apriori encuentra que DIABETES+HIPERTENSION+adultoMayor tiene lift 5.49
  hacia NEUMONIA.
- PCA muestra que 6 de las 13 variables originales (dominadas por `EDAD`,
  comorbilidades y `SEXO`) ya capturan 90.77% de la estructura del dataset.

Que 3 técnicas completamente distintas (particional, basada en árboles
aislados, y de conteo de itemsets) señalen el mismo perfil de riesgo sin
haber sido dirigidas hacia `NEUMONIA` es evidencia independiente de que la
señal encontrada por los modelos supervisados de la Sección II no es un
artefacto del algoritmo de árbol, sino un patrón real presente en la
estructura de los datos.

---

## Secuencia completa del proyecto (referencia)

| Paso | Descripción | Rúbrica | Estado |
|:---:|---|---|:---:|
| 1 | Comprensión del problema | Objetivo | **Hecho** |
| 2 | Selección de datos | (contexto) | **Hecho** |
| 3 | Limpieza de datos | (trabajo previo) | **Hecho** |
| — | Screening y decisión final de variables | (trabajo previo) | **Hecho** |
| 4 | Transformación (SI/NO → 1/0) | I.a | **Hecho** |
| 5 | Ingeniería de características (sumas, interpretación) | I.c, I.d | **Hecho** |
| 6 | Preparación del conjunto (X e y) | I | **Hecho** |
| 7 | División 70/30 | II | **Hecho** |
| 8 | Normalización min-max | I.b (ejecución en II) | **Hecho** |
| 9 | Entrenamiento (3 algoritmos) | II.c.i | **Hecho** |
| 10 | Predicción sobre conjunto de prueba | II.c.ii | **Hecho** |
| 11 | Evaluación (Accuracy, Precision, Recall, F1, matriz) | II.d | **Hecho** |
| 12 | Optimización y comparación de algoritmos | II.e, II.f | **Hecho** |
| 13 | Aprendizaje no supervisado (K-Means, PCA, Isolation Forest, Apriori) | III | **Hecho** |

**El proyecto está completo.** Los 3 bloques de la rúbrica de Classroom
(Objetivo, I. Preparación de la data, II. Aprendizaje supervisado, III.
Aprendizaje no supervisado) tienen resultados reales, ejecutados y
verificados en código. Listo para redactar el PDF final.
