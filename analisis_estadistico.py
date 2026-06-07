import pandas as pd
import numpy as np
from datetime import datetime

CSV_PATH = "CSV_FINAL/COVID19MEXICO_FINAL.csv"

COMORB_COLS = [
    "DIABETES", "EPOC", "ASMA", "INMUSUPR", "HIPERTENSION",
    "OTRA_COM", "CARDIOVASCULAR", "OBESIDAD", "RENAL_CRONICA", "TABAQUISMO",
]

COMORB_LABELS = {
    "DIABETES": "Diabetes",
    "EPOC": "EPOC",
    "ASMA": "Asma",
    "INMUSUPR": "Inmunosupresión",
    "HIPERTENSION": "Hipertensión",
    "OTRA_COM": "Otra comorbilidad",
    "CARDIOVASCULAR": "Enfermedad cardiovascular",
    "OBESIDAD": "Obesidad",
    "RENAL_CRONICA": "Enfermedad renal crónica",
    "TABAQUISMO": "Tabaquismo",
}


def stats_conteo(counts: pd.Series) -> dict:
    """Calcula estadísticas sobre una serie de conteos."""
    arr = counts.values.astype(float)
    mode_vals = counts[counts == counts.max()]  # moda = el grupo con más registros
    mode_label = counts.idxmax()
    mode_n = int(counts.max())
    return {
        "mean":   arr.mean(),
        "max":    int(arr.max()),
        "median": float(np.median(arr)),
        "mode_label": mode_label,
        "mode_n": mode_n,
        "var":    float(arr.var()),
        "std":    float(arr.std()),
        "min":    int(arr.min()),
        "n_grupos": len(arr),
    }


print("Cargando datos...")
df = pd.read_csv(CSV_PATH, low_memory=False, parse_dates=["FECHA_INGRESO", "FECHA_SINTOMAS"])
total = len(df)
print(f"  {total:,} registros cargados.")

# ── CONTEOS POR AGRUPACIÓN ────────────────────────────────────────────────────

# Por año
df["AÑO"] = df["FECHA_INGRESO"].dt.year
by_anio = df.groupby("AÑO").size()
st_anio = stats_conteo(by_anio)

# Por mes (todos los meses del periodo completo)
df["MES"] = df["FECHA_INGRESO"].dt.to_period("M")
by_mes = df.groupby("MES").size()
st_mes = stats_conteo(by_mes)

# Por municipio
by_mun = df.groupby("MUNICIPIO_RES").size()
st_mun = stats_conteo(by_mun)

# Por sexo
SEXO_LABEL = {1: "Femenino", 2: "Masculino", 99: "No especificado"}
by_sexo = df.groupby("SEXO").size()
st_sexo = stats_conteo(by_sexo)

# Por tipo de paciente
TIPO_LABEL = {1: "Ambulatorio", 2: "Hospitalizado"}
by_tipo = df.groupby("TIPO_PACIENTE").size()
st_tipo = stats_conteo(by_tipo)

# Por clasificación COVID
CLAS_LABEL = {
    1: "Confirmado clínico/epid.", 2: "Confirmado comité",
    3: "Confirmado laboratorio",   4: "Inválido laboratorio",
    5: "No realizado lab.",        6: "Sospechoso",
    7: "Negativo SARS-CoV-2",
}
df["CLAS_LABEL"] = df["CLASIFICACION_FINAL_COVID"].map(CLAS_LABEL).fillna("NA")
by_clas = df.groupby("CLASIFICACION_FINAL_COVID").size()
st_clas = stats_conteo(by_clas)

# ── ESTADÍSTICAS DE EDAD (se mantiene) ───────────────────────────────────────
edad = df["EDAD"].dropna().astype(int)
edad = edad[edad <= 120]
edad_mean   = edad.mean()
edad_max    = int(edad.max())
edad_median = int(edad.median())
edad_mode   = int(edad.mode()[0])
edad_var    = edad.var()
edad_std    = edad.std()

# ── OTROS INDICADORES ─────────────────────────────────────────────────────────
n_femenino    = int(by_sexo.get(1, 0))
n_masculino   = int(by_sexo.get(2, 0))
n_ambulatorio = int(by_tipo.get(1, 0))
n_hospitalizado = int(by_tipo.get(2, 0))
n_defuncion   = (df["FECHA_DEF"].notna() & (df["FECHA_DEF"] != "NA")).sum()
confirmados   = df["CLASIFICACION_FINAL_COVID"].isin([1, 2, 3]).sum()
sospechosos   = (df["CLASIFICACION_FINAL_COVID"] == 6).sum()
negativos     = (df["CLASIFICACION_FINAL_COVID"] == 7).sum()
n_neumonia    = (df["NEUMONIA"] == 1).sum()
n_intubado    = (df["INTUBADO"] == 1).sum()
n_uci         = (df["UCI"] == 1).sum()

comorb_results = {}
for col in COMORB_COLS:
    positivos = (df[col] == 1).sum()
    comorb_results[col] = {"n": int(positivos), "pct": positivos / total * 100}
comorb_sorted = sorted(comorb_results.items(), key=lambda x: x[1]["pct"], reverse=True)

hosp_df = df[df["TIPO_PACIENTE"] == 2]
amb_df  = df[df["TIPO_PACIENTE"] == 1]
edad_hosp_mean = hosp_df["EDAD"].mean()
edad_amb_mean  = amb_df["EDAD"].mean()


# ── GENERACIÓN DEL REPORTE ────────────────────────────────────────────────────
fecha_reporte = datetime.now().strftime("%d de %B de %Y")

# Construir tabla de conteos por año
tabla_anios = ""
for anio, cnt in by_anio.items():
    tabla_anios += f"| {anio} | {cnt:,} | {cnt/total*100:.1f}% |\n"

# Tabla por municipio (top 10)
top_mun = by_mun.sort_values(ascending=False).head(10)
tabla_mun = ""
for mun, cnt in top_mun.items():
    tabla_mun += f"| {mun} | {cnt:,} | {cnt/total*100:.1f}% |\n"

# Tabla por clasificación
tabla_clas = ""
for cod, cnt in by_clas.items():
    label = CLAS_LABEL.get(cod, str(cod))
    tabla_clas += f"| {label} | {cnt:,} | {cnt/total*100:.1f}% |\n"

md = f"""# Análisis Estadístico — COVID-19 Querétaro (2020–2026)

**Fecha del análisis:** {fecha_reporte}
**Fuente:** Datos abiertos SSA, entidad 22 (Querétaro)
**Total de registros analizados:** {total:,}

---

## ¿De qué se trata este archivo?

Este documento resume los datos de todos los casos de COVID-19 registrados en el estado de Querétaro entre 2020 y 2026, con base en la información oficial de la Secretaría de Salud. Cada fila representa a una persona atendida médicamente con síntomas respiratorios o diagnóstico de COVID.

Las estadísticas se calculan sobre **la cantidad de registros** agrupados por distintas categorías (año, mes, municipio, tipo de paciente, clasificación diagnóstica). Esto permite entender cómo se distribuye el volumen de casos a lo largo del tiempo y el territorio.

---

## 1. Registros por Año

Se contaron los casos ingresados cada año y se calcularon estadísticas sobre esos {st_anio['n_grupos']} valores.

| Año | Registros | % del total |
|-----|-----------|-------------|
{tabla_anios}
| **Medida** | **Valor** |
|------------|-----------|
| Promedio de casos por año | {st_anio['mean']:,.0f} |
| Máximo (año con más casos) | {st_anio['max']:,} — año {st_anio['mode_label']} |
| Mediana | {st_anio['median']:,.0f} |
| Moda (año más frecuente) | {st_anio['mode_label']} con {st_anio['mode_n']:,} registros |
| Varianza | {st_anio['var']:,.0f} |
| Desviación estándar | {st_anio['std']:,.0f} registros |

> La varianza de **{st_anio['var']:,.0f}** refleja que los años no tuvieron la misma cantidad de casos: hubo picos y valles claros a lo largo de la pandemia.

---

## 2. Registros por Mes

Se contaron los casos por mes calendario ({st_mes['n_grupos']} meses en total).

| Medida | Valor |
|--------|-------|
| Promedio de casos por mes | {st_mes['mean']:,.0f} |
| Máximo (mes con más casos) | {st_mes['max']:,} — {st_mes['mode_label']} |
| Mediana | {st_mes['median']:,.0f} |
| Moda (mes más frecuente) | {st_mes['mode_label']} con {st_mes['mode_n']:,} registros |
| Varianza | {st_mes['var']:,.0f} |
| Desviación estándar | {st_mes['std']:,.0f} registros |

> Con una desv. estándar de **{st_mes['std']:,.0f}** casos, la carga mensual fue muy irregular — hay meses de pico que concentraron el grueso de los contagios.

---

## 3. Registros por Municipio

Querétaro tiene {st_mun['n_grupos']} municipios con al menos un registro. Se muestran los 10 con más casos.

| Municipio (clave) | Registros | % del total |
|-------------------|-----------|-------------|
{tabla_mun}
| **Medida** | **Valor** |
|------------|-----------|
| Promedio de casos por municipio | {st_mun['mean']:,.0f} |
| Máximo (municipio con más casos) | {st_mun['max']:,} — municipio {st_mun['mode_label']} |
| Mediana | {st_mun['median']:,.0f} |
| Moda (municipio más frecuente) | {st_mun['mode_label']} con {st_mun['mode_n']:,} registros |
| Varianza | {st_mun['var']:,.0f} |
| Desviación estándar | {st_mun['std']:,.0f} registros |

> La varianza altísima (**{st_mun['var']:,.0f}**) indica una distribución muy desigual: unos pocos municipios concentran la mayoría de los casos.

---

## 4. Registros por Clasificación Diagnóstica

| Clasificación | Registros | % del total |
|---------------|-----------|-------------|
{tabla_clas}
| **Medida** | **Valor** |
|------------|-----------|
| Promedio de registros por clasificación | {st_clas['mean']:,.0f} |
| Máximo | {st_clas['max']:,} — "{CLAS_LABEL.get(int(by_clas.idxmax()), '')}" |
| Mediana | {st_clas['median']:,.0f} |
| Moda | "{CLAS_LABEL.get(int(by_clas.idxmax()), '')}" con {st_clas['mode_n']:,} registros |
| Varianza | {st_clas['var']:,.0f} |

---

## 5. Registros por Tipo de Atención

| Tipo | Registros | % del total |
|------|-----------|-------------|
| Ambulatorio | {n_ambulatorio:,} | {n_ambulatorio/total*100:.1f}% |
| Hospitalizado | {n_hospitalizado:,} | {n_hospitalizado/total*100:.1f}% |

| Medida | Valor |
|--------|-------|
| Promedio por tipo | {st_tipo['mean']:,.0f} |
| Máximo | {st_tipo['max']:,} |
| Mínimo | {st_tipo['min']:,} |
| Varianza | {st_tipo['var']:,.0f} |

---

## 6. Estadísticas de Edad *(referencia)*

La edad individual de cada paciente es la única variable numérica continua del dataset.

| Medida | Valor |
|--------|-------|
| **Promedio** | {edad_mean:.1f} años |
| **Máximo** | {edad_max} años |
| **Mediana** | {edad_median} años |
| **Moda** | {edad_mode} años |
| **Varianza** | {edad_var:.1f} años² |
| **Desviación estándar** | {edad_std:.1f} años |

---

## 7. Indicadores de Gravedad y Comorbilidades

| Indicador | Casos | % del total |
|-----------|-------|-------------|
| Confirmados COVID | {confirmados:,} | {confirmados/total*100:.1f}% |
| Con neumonía | {n_neumonia:,} | {n_neumonia/total*100:.1f}% |
| Hospitalizados | {n_hospitalizado:,} | {n_hospitalizado/total*100:.1f}% |
| Intubados | {n_intubado:,} | {n_intubado/total*100:.1f}% |
| En UCI | {n_uci:,} | {n_uci/total*100:.1f}% |
| **Defunciones** | {n_defuncion:,} | **{n_defuncion/total*100:.1f}%** |

**Comorbilidades más frecuentes:**

| Condición | Casos | % del total |
|-----------|-------|-------------|
"""

for col, data in comorb_sorted:
    md += f"| {COMORB_LABELS[col]} | {data['n']:,} | {data['pct']:.1f}% |\n"

md += f"""
---

## Resumen ejecutivo

- **{total:,} registros** de Querétaro (2.12% del total nacional de 20.9 millones).
- En promedio, cada año concentró **{st_anio['mean']:,.0f} casos**; el pico fue **{st_anio['max']:,} registros** en {st_anio['mode_label']}.
- Mensualmente, el promedio fue de **{st_mes['mean']:,.0f} casos/mes**, con el mes pico en **{st_mes['mode_label']}** ({st_mes['mode_n']:,} casos).
- La distribución por municipio es muy desigual: la mayoría de los casos se concentra en pocos municipios (varianza: {st_mun['var']:,.0f}).
- El **{confirmados/total*100:.1f}%** de los registros resultó positivo a COVID-19.
- La tasa de mortalidad fue del **{n_defuncion/total*100:.1f}%** ({n_defuncion:,} fallecidos).
- Las comorbilidades más comunes: **{COMORB_LABELS[comorb_sorted[0][0]]}** ({comorb_sorted[0][1]['pct']:.1f}%) y **{COMORB_LABELS[comorb_sorted[1][0]]}** ({comorb_sorted[1][1]['pct']:.1f}%).
"""

output_path = "reporte_estadistico_covid19.md"
with open(output_path, "w", encoding="utf-8") as f:
    f.write(md)

print(f"\nReporte generado: {output_path}")
print("\n── Conteos por AÑO ───────────────────────")
for k, v in by_anio.items():
    print(f"  {k}: {v:,}")
print(f"  → Promedio: {st_anio['mean']:,.0f} | Mediana: {st_anio['median']:,.0f} | Moda: {st_anio['mode_label']} | Varianza: {st_anio['var']:,.0f}")

print("\n── Conteos por MES ───────────────────────")
print(f"  → Promedio: {st_mes['mean']:,.0f} | Mediana: {st_mes['median']:,.0f} | Pico: {st_mes['mode_label']} ({st_mes['mode_n']:,}) | Varianza: {st_mes['var']:,.0f}")

print("\n── Conteos por MUNICIPIO ─────────────────")
print(f"  → Promedio: {st_mun['mean']:,.0f} | Mediana: {st_mun['median']:,.0f} | Máximo mun: {st_mun['mode_label']} ({st_mun['max']:,}) | Varianza: {st_mun['var']:,.0f}")
