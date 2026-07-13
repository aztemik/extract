# Predicción de Neumonía en Pacientes COVID-19 — Querétaro

## 1. Comprensión del problema

**Objetivo del análisis**
Predecir si un paciente diagnosticado con COVID-19 en Querétaro desarrollará neumonía como complicación, utilizando variables demográficas y clínicas conocidas al momento del diagnóstico.

**Lógica temporal**
Las comorbilidades y datos demográficos existen antes de que aparezca la neumonía. El modelo aprende de casos históricos (donde ya se sabe el resultado) para aplicarse a pacientes nuevos donde el desenlace aún no ocurre.

```
Paciente con COVID positivo
        ↓
Variables conocidas al diagnóstico: edad, sexo, comorbilidades...
        ↓
Modelo predice → ¿desarrollará neumonía? (0 = No / 1 = Sí)
```

**Variable objetivo**
`neumonia` — valores: 0 No desarrolló neumonía / 1 Desarrolló neumonía

**Dataset**
- Archivo: `datos_finales_csv/COVID19_QRO_producto_final_TEXT_corregido.csv`
- Total de registros: 443,837
- Casos con neumonía: 24,459 (5.5%)
- Casos sin neumonía: 418,387 (94.5%)

---

## 2. Selección de datos

**Variables del problema**

| Variable CSV | Descripción |
|---|---|
| `EDAD` | Edad del paciente |
| `SEXO` | Sexo (HOMBRE / MUJER) |
| `DIABETES` | Diagnóstico de diabetes |
| `EPOC` | Enfermedad pulmonar obstructiva crónica |
| `ASMA` | Diagnóstico de asma |
| `INMUSUPR` | Inmunosupresión |
| `HIPERTENSION` | Hipertensión |
| `CARDIOVASCULAR` | Enfermedad cardiovascular |
| `OBESIDAD` | Obesidad |
| `RENAL_CRONICA` | Enfermedad renal crónica |
| `TABAQUISMO` | Tabaquismo |
| `TIPO_PACIENTE` | Ambulatorio / Hospitalizado |
| `Días sin atención` | Días entre inicio de síntomas e ingreso |

**Por qué estas variables**

El criterio del Proceso General es usar únicamente variables **conocidas al momento del diagnóstico** — información que el médico ya tiene cuando registra al paciente. Ese criterio de elegibilidad temporal se complementó con un screening empírico
(`screening_variables.py`, sobre `neumonia_limpio.csv`, 441,959 registros) que
mide, variable por variable, si hay señal real para NEUMONIA: análisis
univariado (diferencia de tasas en binarias, diferencia de medias en
numéricas) y multivariado (`RandomForestClassifier` + `permutation_importance`
con `scoring='average_precision'` sobre las 13 predictoras crudas). La tabla
consolidada completa está en `producto2_brief.md` (Cambio 2) y en
`screening_resultados.csv`.

- `EDAD` y `SEXO` — datos demográficos capturados en el registro inicial. Señal medida: EDAD (dif. de medias +13.24 años, importancia por permutación 0.0425 ± 0.0056) y SEXO (dif. de tasas +2.59pp, razón 1.59x, importancia 0.0031 ± 0.0025).
- Comorbilidades (`DIABETES`, `EPOC`, `ASMA`, `INMUSUPR`, `HIPERTENSION`, `CARDIOVASCULAR`, `OBESIDAD`, `RENAL_CRONICA`, `TABAQUISMO`) — condiciones crónicas declaradas al momento del ingreso. Todas muestran diferencia de tasas positiva (entre +0.99pp de TABAQUISMO y +25.95pp de RENAL_CRONICA); en importancia por permutación, `TABAQUISMO` resultó negativa (-0.0011 ± 0.0010) y queda marcada **REVISAR**; `CARDIOVASCULAR` e `INMUSUPR` tienen señal univariada clara pero importancia de permutación cercana a cero, consistente con solapamiento con otras comorbilidades ya en el modelo.
- `TIPO_PACIENTE` — si el paciente entra como ambulatorio u hospitalizado, es información inmediata al registro. En el screening domina el ranking de permutación (0.4056 ± 0.0003, ~9x la siguiente variable) y tiene la mayor diferencia de tasas (+47.12pp, razón 47.19x). **Esto es sospechoso de fuga temporal (data leakage):** muchos pacientes son hospitalizados a causa de la neumonía, por lo que la variable puede estar codificando el desenlace y no un antecedente. Queda documentada como **candidata a exclusión**, pendiente de decisión antes del entrenamiento final — su puntaje alto no se interpreta como validación de que "sirve" en sentido predictivo temprano.
- `Días sin atención` — diferencia entre `FECHA_SINTOMAS` y `FECHA_INGRESO`, calculable en el momento del diagnóstico. Señal medida: dif. de medias +0.93 días, importancia por permutación 0.0473 ± 0.0029 (segunda más alta tras TIPO_PACIENTE).

**Por qué se excluyen INTUBADO y UCI**

Dos razones que se refuerzan entre sí:

1. **Son consecuencias, no causas.** La intubación y el ingreso a UCI ocurren *después* de que se detecta la neumonía, como respuesta a su gravedad. Incluirlas para predecir neumonía sería usar información del futuro para predecir el presente — en modelado predictivo esto se llama **fuga de datos** (*data leakage*): el modelo aprendería con trampa y no serviría para pacientes nuevos donde ese dato aún no existe.

2. **Los datos del CSV lo confirman.** El 90.4% de los registros (401,321 de 443,837) tienen `NO APLICA` tanto en `INTUBADO` como en `UCI`. Esos corresponden exactamente a los 401,321 pacientes **AMBULATORIOS** — personas que nunca llegaron a ese nivel de gravedad. El dato solo existe para el 9.6% hospitalizado, y aun así se registra *después* del diagnóstico de neumonía, no antes.

> **Nota sobre el PDF:** El Proceso General lista `intubado` y `uci` como variables del problema porque su objetivo original era predecir **defunción**, donde neumonía, intubación y UCI funcionan como indicadores de gravedad *previos* al fallecimiento. En nuestro problema predecimos **neumonía**, por lo que intubación y UCI quedan fuera — ya no son previos, son posteriores.

---

## 3. Limpieza de datos

**Eliminar registros con valores no informativos**

| Valor en CSV | Significado | Acción |
|---|---|---|
| `NO APLICA` | Equivale a 97 | Eliminar |
| `SE IGNORA` | Equivale a 98 | Eliminar |
| `NO ESPECIFICADO` | Equivale a 99 | Eliminar |

**Conservar**
- `SI` → dato válido
- `NO` → dato válido

**Revisar además**
- Valores nulos / vacíos
- Duplicados (ver nota)
- Errores de captura en `EDAD` (ej. edad > 110)
- Valores atípicos en `Días sin atención` (ej. > 30 días)

> **Nota sobre duplicados:** no se eliminan en el subconjunto de 14 columnas porque distintos pacientes pueden compartir el mismo perfil (misma edad, sexo y comorbilidades). Eso no es error de captura. La revisión de duplicados debe hacerse sobre el dataset completo (44 columnas).

**Resultados de la limpieza — script `limpieza.py`**

| Criterio | Registros eliminados | Detalle |
|---|---|---|
| NO APLICA / SE IGNORA / NO ESPECIFICADO | 1,677 | NEUMONIA: 991, DIABETES: 477, EPOC: 417, ASMA: 420, INMUSUPR: 412, HIPERTENSION: 414, CARDIOVASCULAR: 421, OBESIDAD: 342, RENAL_CRONICA: 419, TABAQUISMO: 429 |
| Nulos | 0 | Ninguno detectado |
| Duplicados | — | Omitido (ver nota) |
| EDAD > 110 | 8 | Errores de captura |
| Días sin atención > 30 | 193 | Valores atípicos |
| **Total eliminados** | **1,878** | **0.4% del total** |

| Métrica | Valor |
|---|---|
| Registros originales | 443,837 |
| Registros finales | 441,959 |
| Distribución NEUMONIA: NO | 417,555 (94.5%) |
| Distribución NEUMONIA: SI | 24,404 (5.5%) |
| EDAD — mín / máx / media | 0 / 110 / 37.3 años |
| Días sin atención — mín / máx / media | 0 / 30 / 2.9 días |

**Archivo generado:** `datos_finales_csv/neumonia_limpio.csv` — 441,959 registros · 14 columnas

---

## 4. Transformación de datos

### Estado actual de las variables (antes de transformar)

Fuente: `datos_finales_csv/neumonia_limpio.csv` · 441,959 registros

**Variables de texto binario SI / NO** — conversión directa SI→1, NO→0

| Variable | NO | SI | Notas |
|---|---|---|---|
| `NEUMONIA` (objetivo) | 417,555 (94.5%) | 24,404 (5.5%) | Dataset desbalanceado |
| `DIABETES` | 406,175 (91.9%) | 35,784 (8.1%) | |
| `HIPERTENSION` | 392,228 (88.7%) | 49,731 (11.3%) | La más frecuente |
| `OBESIDAD` | 398,337 (90.1%) | 43,622 (9.9%) | |
| `TABAQUISMO` | 413,704 (93.6%) | 28,255 (6.4%) | |
| `ASMA` | 435,599 (98.6%) | 6,360 (1.4%) | |
| `CARDIOVASCULAR` | 437,295 (98.9%) | 4,664 (1.1%) | |
| `RENAL_CRONICA` | 436,311 (98.7%) | 5,648 (1.3%) | |
| `INMUSUPR` | 438,546 (99.2%) | 3,413 (0.8%) | |
| `EPOC` | 438,862 (99.3%) | 3,097 (0.7%) | La menos frecuente |

**Variables de texto con valores distintos a SI/NO** — conversión con mapeo propio

| Variable | Valor A | Valor B | Conversión |
|---|---|---|---|
| `SEXO` | MUJER: 246,497 (55.8%) | HOMBRE: 195,462 (44.2%) | HOMBRE→1, MUJER→0 |
| `TIPO_PACIENTE` | AMBULATORIO: 399,739 (90.4%) | HOSPITALIZADO: 42,220 (9.6%) | HOSPITALIZADO→1, AMBULATORIO→0 |

> Estas dos variables **no** usan SI/NO — tienen sus propios valores de texto. Se convierten a 0/1 con el mapeo indicado, no con el reemplazo general de SI/NO.

**Variables numéricas** — ya están en formato correcto, no requieren conversión

| Variable | Rango | Media | Acción |
|---|---|---|---|
| `EDAD` | 0 – 110 años | 37.3 | Sin cambio |
| `Días sin atención` | 0 – 30 días | 2.9 | Sin cambio |

### Mapa de conversión completo

| Variable | Valor original | Valor transformado |
|---|---|---|
| `NEUMONIA`, `DIABETES`, `EPOC`, `ASMA`, `INMUSUPR`, `HIPERTENSION`, `CARDIOVASCULAR`, `OBESIDAD`, `RENAL_CRONICA`, `TABAQUISMO` | `SI` | `1` |
| (mismas de arriba) | `NO` | `0` |
| `SEXO` | `HOMBRE` | `1` |
| `SEXO` | `MUJER` | `0` |
| `TIPO_PACIENTE` | `HOSPITALIZADO` | `1` |
| `TIPO_PACIENTE` | `AMBULATORIO` | `0` |
| `EDAD`, `Días sin atención` | numérico | sin cambio |

---

## 5. Ingeniería de características

**`adultoMayor`**
Indicador de edad avanzada, factor de riesgo para complicaciones respiratorias.
- 0 → menor de 60 años
- 1 → 60 años o más

**`totalComorbilidades`**
Conteo de condiciones crónicas del paciente.
- Sumar: `diabetes + epoc + asma + inmusupr + hipertension + cardiovascular + obesidad + renalCronica`
- Rango esperado: 0 a 8

**`riesgoMetabolico`**
Combinación de las comorbilidades con mayor asociación a inflamación sistémica.
- Sumar: `diabetes + hipertension + obesidad`
- Rango esperado: 0 a 3

**`atencionTardia`**
Indicador de retraso en buscar atención médica, posible señal de mayor gravedad al llegar.
- 0 → `Días sin atención` ≤ 3
- 1 → `Días sin atención` > 3

---

## 6. Preparación del conjunto de datos

**Variables predictoras (X)**
`edad, sexo, tipoPaciente, adultoMayor, totalComorbilidades, riesgoMetabolico, atencionTardia, tabaquismo, epoc, asma`

**Variable objetivo (y)**
`neumonia`

---

## 7. División de los datos

| Conjunto | Proporción |
|---|---|
| Entrenamiento | 70% |
| Prueba | 30% |

---

## 8. Normalización o escalamiento

Solo necesario para algoritmos sensibles a la escala de las variables.

| Requiere normalización | No requiere normalización |
|---|---|
| KNN | Árbol de decisión |
| Redes neuronales | Random Forest |
| SVM | |

---

## Progreso del proyecto

| Paso | Descripción | Estado | Archivo / Resultado |
|:---:|---|:---:|---|
| 1 | Comprensión del problema | Hecho | Sección 1 de este documento |
| 2 | Selección de datos | Hecho | Sección 2 de este documento |
| 3 | Limpieza de datos | **Hecho** | `datos_finales_csv/neumonia_limpio.csv` · 441,959 registros |
| 4 | Transformación de datos | Pendiente | Sección 4 — convertir SI/NO a 1/0 |
| 5 | Ingeniería de características | Pendiente | Sección 5 — crear adultoMayor, totalComorbilidades, etc. |
| 6 | Preparación del conjunto | Pendiente | Sección 6 — definir X e y |
| 7 | División 70/30 | Pendiente | Sección 7 |
| 8 | Normalización | Pendiente | Sección 8 — solo si se usa KNN/SVM/Red Neuronal |
| 9 | Entrenamiento del modelo | Pendiente | Algoritmo: Árbol de Decisión |
| 10 | Predicción | Pendiente | Aplicar modelo al conjunto de prueba |
| 11 | Evaluación del modelo | Pendiente | Accuracy, Precision, Recall, F1-Score |
| 12 | Interpretación | Pendiente | Variables más importantes |

**Siguiente paso:** ejecutar la transformación de datos (paso 4) sobre `neumonia_limpio.csv`.
