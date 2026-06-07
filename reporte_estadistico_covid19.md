# Análisis Estadístico — COVID-19 Querétaro (2020–2026)

**Fecha del análisis:** 25 de May de 2026
**Fuente:** Datos abiertos SSA, entidad 22 (Querétaro)
**Total de registros analizados:** 438,357

---

## ¿De qué se trata este archivo?

Este documento resume los datos de todos los casos de COVID-19 registrados en el estado de Querétaro entre 2020 y 2026, con base en la información oficial de la Secretaría de Salud. Cada fila representa a una persona atendida médicamente con síntomas respiratorios o diagnóstico de COVID.

Las estadísticas se calculan sobre **la cantidad de registros** agrupados por distintas categorías (año, mes, municipio, tipo de paciente, clasificación diagnóstica). Esto permite entender cómo se distribuye el volumen de casos a lo largo del tiempo y el territorio.

---

## 1. Registros por Año

Se contaron los casos ingresados cada año y se calcularon estadísticas sobre esos 7 valores.

| Año | Registros | % del total |
|-----|-----------|-------------|
| 2020 | 73,339 | 16.7% |
| 2021 | 165,589 | 37.8% |
| 2022 | 141,268 | 32.2% |
| 2023 | 41,400 | 9.4% |
| 2024 | 9,911 | 2.3% |
| 2025 | 5,998 | 1.4% |
| 2026 | 852 | 0.2% |

| **Medida** | **Valor** |
|------------|----------|
| Promedio de casos por año | 62,622 |
| Máximo (año con más casos) | 165,589 — año 2021 |
| Mediana | 41,400 |
| Moda (año más frecuente) | 2021 con 165,589 registros |
| Varianza | 3,878,983,368 |
| Desviación estándar | 62,281 registros |

> La varianza de **3,878,983,368** refleja que los años no tuvieron la misma cantidad de casos: hubo picos y valles claros a lo largo de la pandemia.

---

## 2. Registros por Mes

Se contaron los casos por mes calendario (77 meses en total).

| Medida | Valor |
|--------|-------|
| Promedio de casos por mes | 5,693 |
| Máximo (mes con más casos) | 45,973 — 2022-01 |
| Mediana | 2,299 |
| Moda (mes más frecuente) | 2022-01 con 45,973 registros |
| Varianza | 68,742,887 |
| Desviación estándar | 8,291 registros |

> Con una desv. estándar de **8,291** casos, la carga mensual fue muy irregular — hay meses de pico que concentraron el grueso de los contagios.

---

## 3. Registros por Municipio

Querétaro tiene 156 municipios con al menos un registro. Se muestran los 10 con más casos.

| Municipio (clave) | Registros | % del total |
|-------------------|-----------|-------------|
| 14 | 283,928 | 64.8% |
| 16 | 43,329 | 9.9% |
| 6 | 24,702 | 5.6% |
| 11 | 21,927 | 5.0% |
| 12 | 12,077 | 2.8% |
| 4 | 7,249 | 1.7% |
| 5 | 5,555 | 1.3% |
| 9 | 5,396 | 1.2% |
| 17 | 5,251 | 1.2% |
| 7 | 3,862 | 0.9% |

| **Medida** | **Valor** |
|------------|----------|
| Promedio de casos por municipio | 2,810 |
| Máximo (municipio con más casos) | 283,928 — municipio 14 |
| Mediana | 19 |
| Moda (municipio más frecuente) | 14 con 283,928 registros |
| Varianza | 530,074,286 |
| Desviación estándar | 23,023 registros |

> La varianza altísima (**530,074,286**) indica una distribución muy desigual: unos pocos municipios concentran la mayoría de los casos.

---

## 4. Registros por Clasificación Diagnóstica

| Clasificación | Registros | % del total |
|---------------|-----------|-------------|
| Confirmado clínico/epid. | 2,975 | 0.7% |
| Confirmado comité | 102 | 0.0% |
| Confirmado laboratorio | 199,461 | 45.5% |
| Inválido laboratorio | 82 | 0.0% |
| No realizado lab. | 2,378 | 0.5% |
| Sospechoso | 9,191 | 2.1% |
| Negativo SARS-CoV-2 | 224,168 | 51.1% |

| **Medida** | **Valor** |
|------------|----------|
| Promedio de registros por clasificación | 62,622 |
| Máximo | 224,168 — "Negativo SARS-CoV-2" |
| Mediana | 2,975 |
| Moda | "Negativo SARS-CoV-2" con 224,168 registros |
| Varianza | 8,954,857,135 |

---

## 5. Registros por Tipo de Atención

| Tipo | Registros | % del total |
|------|-----------|-------------|
| Ambulatorio | 397,653 | 90.7% |
| Hospitalizado | 40,704 | 9.3% |

| Medida | Valor |
|--------|-------|
| Promedio por tipo | 219,178 |
| Máximo | 397,653 |
| Mínimo | 40,704 |
| Varianza | 31,853,147,150 |

---

## 6. Estadísticas de Edad *(referencia)*

La edad individual de cada paciente es la única variable numérica continua del dataset.

| Medida | Valor |
|--------|-------|
| **Promedio** | 37.3 años |
| **Máximo** | 117 años |
| **Mediana** | 35 años |
| **Moda** | 27 años |
| **Varianza** | 297.8 años² |
| **Desviación estándar** | 17.3 años |

---

## 7. Indicadores de Gravedad y Comorbilidades

| Indicador | Casos | % del total |
|-----------|-------|-------------|
| Confirmados COVID | 202,538 | 46.2% |
| Con neumonía | 23,488 | 5.4% |
| Hospitalizados | 40,704 | 9.3% |
| Intubados | 3,479 | 0.8% |
| En UCI | 1,089 | 0.2% |
| **Defunciones** | 9,310 | **2.1%** |

**Comorbilidades más frecuentes:**

| Condición | Casos | % del total |
|-----------|-------|-------------|
| Hipertensión | 49,006 | 11.2% |
| Obesidad | 43,220 | 9.9% |
| Diabetes | 35,168 | 8.0% |
| Tabaquismo | 27,961 | 6.4% |
| Otra comorbilidad | 6,462 | 1.5% |
| Asma | 6,290 | 1.4% |
| Enfermedad renal crónica | 5,436 | 1.2% |
| Enfermedad cardiovascular | 4,562 | 1.0% |
| Inmunosupresión | 3,322 | 0.8% |
| EPOC | 3,028 | 0.7% |

---

## Resumen ejecutivo

- **438,357 registros** de Querétaro (2.12% del total nacional de 20.9 millones).
- En promedio, cada año concentró **62,622 casos**; el pico fue **165,589 registros** en 2021.
- Mensualmente, el promedio fue de **5,693 casos/mes**, con el mes pico en **2022-01** (45,973 casos).
- La distribución por municipio es muy desigual: la mayoría de los casos se concentra en pocos municipios (varianza: 530,074,286).
- El **46.2%** de los registros resultó positivo a COVID-19.
- La tasa de mortalidad fue del **2.1%** (9,310 fallecidos).
- Las comorbilidades más comunes: **Hipertensión** (11.2%) y **Obesidad** (9.9%).
