# Reporte: Concatenación de Archivos Filtrados — COVID-19 Querétaro (2020–2026)

**Script:** `paso2_concatenacion.py`
**Depende de:** `reporte_filtrado.md` y `paso1_filtrado.py` (paso1)
**Salida:** `CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_concat.csv`

---

## Objetivo

Unir los 7 archivos filtrados por entidad 22 en un único CSV longitudinal,
en orden cronológico 2020 → 2026, sin modificar ni eliminar ningún registro.
La deduplicación cross-año se delega al paso siguiente (`paso3_deduplicacion.py`).

---

## Resultado por archivo

| Archivo | Filas leídas  | % del total | Tiempo aprox. | Memoria final | Delta RAM |
|---------|:-------------:|:-----------:|:-------------:|:-------------:|:---------:|
| 2020    | 76,126        | 17.14 %     | —             | 78 MB         | +10 MB    |
| 2021    | 164,024       | 36.92 %     | —             | 84 MB         | +7 MB     |
| 2022    | 140,456       | 31.62 %     | —             | 88 MB         | +4 MB     |
| 2023    | 41,056        |  9.24 %     | —             | 88 MB         | ±0 MB     |
| 2024    | 9,888         |  2.23 %     | —             | 88 MB         | ±0 MB     |
| 2025    | 5,922         |  1.33 %     | —             | 88 MB         | ±0 MB     |
| 2026    | 6,806         |  1.53 %     | —             | 88 MB         | ±0 MB     |
| **Total** | **444,278** | **100 %**   | **3.3 s**     |               |           |

---

## Resumen general

| Métrica                      | Valor                                              |
|------------------------------|----------------------------------------------------|
| Archivos de entrada          | 7 (`CSV_FILTRADOS_nac_res_22/`)                    |
| Total filas concatenadas     | 444,278                                            |
| Duplicados eliminados        | 0 (no aplica — responsabilidad del paso3)          |
| Tiempo total de ejecución    | 3.3 s                                              |
| RAM máxima                   | 88 MB (estable desde el tercer archivo)            |
| Archivo generado             | `COVID19MEXICO_nac_res_22_concat.csv`              |

---

## Distribución por año

2021 y 2022 concentran casi el 70% del total, reflejo directo de las olas
delta y ómicron en Querétaro. Los años 2024–2026 suman apenas el 5% por la
transición a vigilancia centinela a nivel nacional.

```
2020  ████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  17.1%   (76,126)
2021  ██████████████████░░░░░░░░░░░░░░░░░░░░░░  36.9%  (164,024)
2022  ███████████████░░░░░░░░░░░░░░░░░░░░░░░░░  31.6%  (140,456)
2023  ████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░   9.2%   (41,056)
2024  █░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░   2.2%    (9,888)
2025  ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░   1.3%    (5,922)
2026  ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░   1.5%    (6,806)
```

---

## Comportamiento de memoria

El crecimiento escalonado (+10 MB en 2020, +7 MB en 2021, +4 MB en 2022)
corresponde a la inicialización del proceso y las primeras escrituras del
archivo de salida. A partir de 2023 la memoria se mantiene completamente
estable en 88 MB, ya que el script opera en streaming (los chunks se escriben
y liberan inmediatamente) y no acumula ninguna estructura en memoria entre
archivos.

---

## Esquema de salida

El archivo `COVID19MEXICO_nac_res_22_concat.csv` conserva las **43 columnas**
del esquema canónico. Su contenido es la unión ordenada de los 7 archivos
filtrados, sin ninguna transformación adicional.

| Métrica               | Valor                                            |
|-----------------------|--------------------------------------------------|
| Columnas              | 43 (esquema canónico sin cambios)                |
| Filas                 | 444,278                                          |
| Orden                 | Cronológico: 2020 → 2021 → … → 2026             |
| Deduplicación         | Aplicada — ver `reporte_deduplicacion.md`        |
