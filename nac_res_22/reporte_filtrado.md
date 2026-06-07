# Reporte: Filtrado por Entidad y Residencia 22 — COVID-19 México (2020–2026)

**Script:** `paso1_filtrado.py`
**Depende de:** `reporte_deduplicacion.md` y `paso4_deduplicacion.py` (paso4 general)
**Salida:** `CSV_FILTRADOS_nac_res_22/` — 7 archivos, 43 columnas cada uno

---

## Objetivo

Reducir el universo de 20,924,988 registros nacionales a los casos que tienen
vínculo con la **entidad 22 (Querétaro)**, ya sea porque el paciente nació allí
(`ENTIDAD_NAC == "22"`) o porque reside allí (`ENTIDAD_RES == "22"`). El criterio
es inclusivo (OR): basta con que se cumpla una de las dos condiciones.

---

## Criterio de filtrado

```
mask = (ENTIDAD_NAC.strip() == "22") | (ENTIDAD_RES.strip() == "22")
```

El `.strip()` elimina espacios o caracteres invisibles que el CSV pudiera traer
en los códigos de entidad antes de comparar.

---

## Resultado por archivo

| Archivo | Entrada       | ENTIDAD_NAC == 22 | ENTIDAD_RES == 22 | Ambas == 22 | **Pasaron** | %     | Tiempo | Mem. final |
|---------|:-------------:|:-----------------:|:-----------------:|:-----------:|:-----------:|:-----:|:------:|:----------:|
| 2020    | 3,868,396     | 46,593            | 71,451            | 41,918      | **76,126**  | 1.97% | 8.0 s  | 85 MB      |
| 2021    | 8,830,345     | 109,866           | 154,917           | 100,759     | **164,024** | 1.86% | 19.0 s | 85 MB      |
| 2022    | 6,451,944     | 95,593            | 134,767           | 89,904      | **140,456** | 2.18% | 13.7 s | 86 MB      |
| 2023    | 1,222,219     | 26,910            | 39,898            | 25,752      | **41,056**  | 3.36% | 2.7 s  | 86 MB      |
| 2024    | 177,618       | 7,065             | 9,657             | 6,834       | **9,888**   | 5.57% | 0.4 s  | 86 MB      |
| 2025    | 157,142       | 4,198             | 5,748             | 4,024       | **5,922**   | 3.77% | 0.4 s  | 86 MB      |
| 2026    | 217,324       | 4,855             | 6,579             | 4,628       | **6,806**   | 3.13% | 0.5 s  | 86 MB      |
| **Total** | **20,924,988** | **295,080**    | **423,017**       | **273,819** | **444,278** | **2.12%** | **~44.7 s** | |

> **Ambas == 22** se deduce como `ENTIDAD_NAC + ENTIDAD_RES − total` (principio de inclusión-exclusión).

---

## Resumen general

| Métrica                        | Valor                      |
|--------------------------------|----------------------------|
| Total filas de entrada         | 20,924,988                 |
| Total filas eliminadas         | 20,480,710                 |
| Total ENTIDAD_NAC == 22        | 295,080                    |
| Total ENTIDAD_RES == 22        | 423,017                    |
| Total con ambas == 22          | 273,819                    |
| **Total filas que pasaron**    | **444,278  (2.12 %)**      |
| Tiempo total de ejecución      | ~41.8 s                    |
| Pico de RAM                    | 91 MB (estable, sin crecer)|

---

## Interpretación de los contadores

Los contadores de NAC y RES se solapan: un registro puede cumplir ambas
condiciones al mismo tiempo. La relación entre ellos es:

```
total_pasaron = n_nac + n_res − n_ambas
```

Por tanto, desglosando el total **444,278** por tipo de vínculo:

| Vínculo con entidad 22               | Registros | % del total filtrado |
|--------------------------------------|:---------:|:--------------------:|
| Solo nació en Qro. (NAC, no RES)     |  21,261   |  4.79 %              |
| Solo reside en Qro. (RES, no NAC)    | 149,198   | 33.58 %              |
| Nació **y** reside en Qro.           | 273,819   | 61.63 %              |
| **Total**                            | **444,278** | **100 %**          |

La mayoría de los registros (61.6%) corresponde a personas nacidas y residentes
en Querétaro. Los registros con solo residencia (33.6%) son personas nacidas en
otro estado que residen en Querétaro al momento del diagnóstico. El grupo más
pequeño (4.8%) son queretanos de nacimiento que residen en otro estado.

---

## Tendencia por año

El porcentaje de registros que pasan el filtro varía entre años:

| Año  | % filtrado | Observación                                          |
|:----:|:----------:|------------------------------------------------------|
| 2020 | 1.97 %     | Año de inicio de la pandemia                         |
| 2021 | 1.86 %     | Año con más registros nacionales (8.8 M)             |
| 2022 | 2.18 %     | Año ómicron — volumen alto, Qro. mantiene proporción |
| 2023 | 3.36 %     | Caída fuerte del volumen nacional; Qro. menos        |
| 2024 | 5.57 %     | Volumen nacional muy reducido; sesgo por vigilancia  |
| 2025 | 3.77 %     | Continuación de vigilancia reducida                  |
| 2026 | 3.13 %     | Datos parciales del año en curso                     |

El incremento del porcentaje en 2024–2026 no implica más casos en Querétaro
sino que el denominador nacional cayó drásticamente (de ~20 M en 2020-2022 a
~550 K en 2024-2026) por la transición de vigilancia universal a centinela.

---

## Correcciones aplicadas al script

| Problema original                       | Corrección aplicada                                         |
|-----------------------------------------|-------------------------------------------------------------|
| Docstring decía "Paso 3"                | Corregido a "Paso 1"                                        |
| Banner de consola decía "PASO 3"        | Corregido a "PASO 1"                                        |
| `write_header = False` incondicional    | Ahora solo se activa cuando se escribe un chunk con filas   |
| Sin desglose NAC / RES                  | Agregados contadores `n_nac` y `n_res` por separado         |

---

## Esquema de salida

Los archivos en `CSV_FILTRADOS_nac_res_22/` conservan las **43 columnas** del esquema
canónico definido en el paso2 general. La única diferencia respecto a
`CSV_DEDUPLICADOS/` es que cada archivo contiene únicamente los registros
vinculados a la entidad 22.

| Métrica                        | Valor                              |
|--------------------------------|------------------------------------|
| Archivos de entrada            | 7 (`CSV_DEDUPLICADOS/`)            |
| Archivos de salida             | 7 (`CSV_FILTRADOS_nac_res_22/`)               |
| Columnas por archivo           | 43 (sin cambio)                    |
| Filas totales                  | 444,278                            |
| Criterio de filtro             | `ENTIDAD_NAC == "22"` OR `ENTIDAD_RES == "22"` |
