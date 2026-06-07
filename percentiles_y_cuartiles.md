# Percentiles y Cuartiles — Guía y Aplicación al Dataset COVID-19 Querétaro

---

## ¿Qué es un percentil?

Un **percentil** te dice cuántos datos quedan *por debajo* de cierto valor.

> **Ejemplo simple:** Si en un examen sacaste 80 y estás en el percentil 90, significa que el 90% de los estudiantes sacó menos que tú. Solo el 10% sacó más.

Se escriben como **P10, P25, P50, P75, P90**, etc.

---

## ¿Qué son los cuartiles?

Los **cuartiles** son simplemente 3 percentiles específicos que dividen los datos en 4 partes iguales:

| Cuartil | Equivale a | Significado |
|---------|-----------|-------------|
| **Q1** | P25 | El 25% de los datos está por debajo |
| **Q2** | P50 (mediana) | La mitad de los datos está por debajo |
| **Q3** | P75 | El 75% de los datos está por debajo |

Imagina 100 personas ordenadas de menor a mayor: Q1 es la persona 25, Q2 es la 50, Q3 es la 75.

### ¿Qué es el IQR?

El **IQR** (rango intercuartil) es la distancia entre Q3 y Q1:

```
IQR = Q3 − Q1
```

Representa la zona "central" donde vive el **50% del medio** de los datos, descartando los extremos. Es útil para detectar valores atípicos (outliers).

---

## ¿Para qué sirven?

| Situación | Herramienta útil |
|-----------|-----------------|
| Entender dónde se concentran los datos | Cuartiles (Q1, Q2, Q3) |
| Detectar valores extremos o raros | IQR — todo lo que esté muy lejos de Q1 o Q3 es sospechoso |
| Comparar grupos | Comparar sus percentiles, no solo el promedio |
| El promedio se distorsiona por outliers | Usar la mediana (Q2) en su lugar |

---

## Aplicación al dataset COVID-19 Querétaro

### 1. Edad de los pacientes

| Percentil / Cuartil | Valor | Interpretación |
|---------------------|-------|----------------|
| P10 (mínimo típico) | 19 años | El 10% de los pacientes tenía menos de 19 años |
| **Q1 — P25** | 26 años | 1 de cada 4 pacientes tenía menos de 26 años |
| **Q2 — P50** (mediana) | 35 años | La mitad de los pacientes tenía menos de 35 años |
| **Q3 — P75** | 48 años | 3 de cada 4 pacientes tenía menos de 48 años |
| P90 | 61 años | Solo el 10% tenía más de 61 años |
| P95 | 69 años | Solo el 5% tenía más de 69 años |
| P99 | 84 años | Solo el 1% tenía más de 84 años |
| **IQR** | **22 años** | El 50% central de los pacientes tenía entre 26 y 48 años |

> **En palabras simples:** La pandemia golpeó sobre todo a personas de entre **26 y 48 años**. Los mayores de 61 años fueron casos relativamente poco frecuentes, aunque concentraron la mayor gravedad.

---

### 2. Casos por mes

| Cuartil | Valor | Interpretación |
|---------|-------|----------------|
| Q1 — P25 | 632 casos | El 25% de los meses tuvo menos de 632 casos |
| Q2 — P50 | 2,299 casos | La mitad de los meses tuvo menos de 2,299 casos |
| Q3 — P75 | 7,251 casos | Solo el 25% de los meses superó los 7,251 casos |
| P90 | 15,425 casos | Solo 1 de cada 10 meses superó los 15,425 casos |
| P95 | 22,984 casos | Solo 1 de cada 20 meses superó los 22,984 casos |
| **IQR** | **6,619 casos** | — |
| Mínimo | 16 casos | Mes más tranquilo del periodo |
| Máximo | 45,973 casos | Pico de la pandemia (enero 2022) |

> **En palabras simples:** La mayoría de los meses fue relativamente tranquila (mediana 2,299). El pico de enero 2022 (45,973 casos) es un **outlier extremo** — está muy por encima de P95, lo que confirma que fue un evento excepcional, no la norma.

---

### 3. Casos por municipio

| Cuartil | Valor | Interpretación |
|---------|-------|----------------|
| Q1 — P25 | 4 casos | El 25% de los municipios tuvo 4 casos o menos |
| Q2 — P50 | 19 casos | La mitad de los municipios tuvo 19 casos o menos |
| Q3 — P75 | 110 casos | El 75% de los municipios tuvo menos de 110 casos |
| P90 | 1,676 casos | Solo el 10% de los municipios superó los 1,676 casos |
| P95 | 5,287 casos | Solo el 5% de los municipios superó los 5,287 casos |
| **IQR** | **106 casos** | — |
| Máximo | 283,928 casos | Municipio 14 (Querétaro capital) |

> **En palabras simples:** El municipio 14 es un **outlier masivo** — concentra 283,928 casos cuando el 95% de los municipios no llega a 5,287. Esto confirma que la pandemia fue esencialmente un fenómeno urbano concentrado en la capital.

---

## Resumen visual (EDAD)

```
|--10%--|----Q1----|----Q2----|----Q3----|----90%----|--99%--|
0      19         26         35         48          61      84    117
                  |←───── IQR = 22 años ─────→|
```

El 50% central de los pacientes tenía entre **26 y 48 años**.

---

## Conclusión clave

El promedio puede engañar cuando hay valores extremos. En este dataset:
- El municipio 14 **infla el promedio** de casos por municipio (2,810) muy por encima de la mediana real (19).
- Enero 2022 **infla el promedio** mensual (5,693) por encima de lo que fue un mes típico (2,299).

Los **cuartiles y percentiles** cuentan la historia real de la distribución, no la distorsionada por los picos.
