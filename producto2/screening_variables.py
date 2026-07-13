"""
screening_variables.py

Screening variable por variable para justificar la seleccion de las 13
predictoras del analisis de NEUMONIA en pacientes COVID-19 (Queretaro).

Este script NO modifica datos_finales_csv/neumonia_limpio.csv. La
transformacion SI/NO -> 0/1 se hace en memoria, solo para el analisis B
(RandomForest + permutation_importance). No es el entrenamiento final
(eso ocurre despues, con 3 algoritmos, en otro script).

Analisis A (univariado): crosstabs de tasa de NEUMONIA por grupo en las
binarias, y medias/medianas por clase en las numericas.

Analisis B (multivariado): un RandomForest sobre las 13 predictoras
crudas (sin ingenieria de caracteristicas), con permutation_importance
sobre el set de prueba usando average_precision (no accuracy, por el
desbalance 94.5/5.5).

Salida: consola + tabla consolidada guardada en screening_resultados.csv
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.inspection import permutation_importance

RANDOM_STATE = 42
CSV_PATH = "datos_finales_csv/neumonia_limpio.csv"
OUT_PATH = "screening_resultados.csv"

BINARIAS_SI_NO = [
    "DIABETES", "EPOC", "ASMA", "INMUSUPR", "HIPERTENSION",
    "CARDIOVASCULAR", "OBESIDAD", "RENAL_CRONICA", "TABAQUISMO",
]
NUMERICAS = ["EDAD", "Días sin atención"]

PREDICTORAS_13 = [
    "EDAD", "SEXO", "DIABETES", "EPOC", "ASMA", "INMUSUPR",
    "HIPERTENSION", "CARDIOVASCULAR", "OBESIDAD", "RENAL_CRONICA",
    "TABAQUISMO", "TIPO_PACIENTE", "Días sin atención",
]


def linea(titulo):
    print("\n" + "=" * 78)
    print(titulo)
    print("=" * 78)


# ---------------------------------------------------------------------------
# Carga
# ---------------------------------------------------------------------------
df = pd.read_csv(CSV_PATH)
n_total = len(df)
tasa_base = (df["NEUMONIA"] == "SI").mean()

linea("TASA BASE GLOBAL DE NEUMONIA")
print(f"Registros: {n_total:,}")
print(f"NEUMONIA = SI: {(df['NEUMONIA'] == 'SI').sum():,} ({tasa_base:.4%})")
print(f"NEUMONIA = NO: {(df['NEUMONIA'] == 'NO').sum():,} ({1 - tasa_base:.4%})")

# ---------------------------------------------------------------------------
# ANALISIS A - UNIVARIADO
# ---------------------------------------------------------------------------
linea("ANALISIS A - UNIVARIADO: BINARIAS SI/NO")

resultados_univariado = {}

for col in BINARIAS_SI_NO:
    tasa_si = (df.loc[df[col] == "SI", "NEUMONIA"] == "SI").mean()
    tasa_no = (df.loc[df[col] == "NO", "NEUMONIA"] == "SI").mean()
    dif_abs = tasa_si - tasa_no
    razon = tasa_si / tasa_no if tasa_no > 0 else float("nan")
    n_si = (df[col] == "SI").sum()
    n_no = (df[col] == "NO").sum()
    resultados_univariado[col] = {
        "tasa_grupo_SI": tasa_si,
        "tasa_grupo_NO": tasa_no,
        "dif_abs": dif_abs,
        "razon": razon,
        "n_SI": n_si,
        "n_NO": n_no,
    }
    print(
        f"{col:16s} | tasa NEUMONIA si {col}=SI: {tasa_si:.4%} (n={n_si:,})  "
        f"| tasa si {col}=NO: {tasa_no:.4%} (n={n_no:,})  "
        f"| dif abs: {dif_abs:+.4%}  | razon: {razon:.2f}x"
    )

linea("ANALISIS A - UNIVARIADO: SEXO Y TIPO_PACIENTE")

# SEXO
tasa_hombre = (df.loc[df["SEXO"] == "HOMBRE", "NEUMONIA"] == "SI").mean()
tasa_mujer = (df.loc[df["SEXO"] == "MUJER", "NEUMONIA"] == "SI").mean()
dif_sexo = tasa_hombre - tasa_mujer
razon_sexo = tasa_hombre / tasa_mujer if tasa_mujer > 0 else float("nan")
print(
    f"SEXO             | tasa NEUMONIA HOMBRE: {tasa_hombre:.4%} "
    f"(n={(df['SEXO'] == 'HOMBRE').sum():,})  "
    f"| tasa MUJER: {tasa_mujer:.4%} (n={(df['SEXO'] == 'MUJER').sum():,})  "
    f"| dif abs: {dif_sexo:+.4%}  | razon: {razon_sexo:.2f}x"
)
resultados_univariado["SEXO"] = {
    "tasa_grupo_SI": tasa_hombre,  # grupo "alto" = HOMBRE
    "tasa_grupo_NO": tasa_mujer,
    "dif_abs": dif_sexo,
    "razon": razon_sexo,
    "n_SI": (df["SEXO"] == "HOMBRE").sum(),
    "n_NO": (df["SEXO"] == "MUJER").sum(),
}

# TIPO_PACIENTE
tasa_hosp = (df.loc[df["TIPO_PACIENTE"] == "HOSPITALIZADO", "NEUMONIA"] == "SI").mean()
tasa_amb = (df.loc[df["TIPO_PACIENTE"] == "AMBULATORIO", "NEUMONIA"] == "SI").mean()
dif_tipo = tasa_hosp - tasa_amb
razon_tipo = tasa_hosp / tasa_amb if tasa_amb > 0 else float("nan")
print(
    f"TIPO_PACIENTE    | tasa NEUMONIA HOSPITALIZADO: {tasa_hosp:.4%} "
    f"(n={(df['TIPO_PACIENTE'] == 'HOSPITALIZADO').sum():,})  "
    f"| tasa AMBULATORIO: {tasa_amb:.4%} "
    f"(n={(df['TIPO_PACIENTE'] == 'AMBULATORIO').sum():,})  "
    f"| dif abs: {dif_tipo:+.4%}  | razon: {razon_tipo:.2f}x"
)
resultados_univariado["TIPO_PACIENTE"] = {
    "tasa_grupo_SI": tasa_hosp,
    "tasa_grupo_NO": tasa_amb,
    "dif_abs": dif_tipo,
    "razon": razon_tipo,
    "n_SI": (df["TIPO_PACIENTE"] == "HOSPITALIZADO").sum(),
    "n_NO": (df["TIPO_PACIENTE"] == "AMBULATORIO").sum(),
}

linea("ANALISIS A - UNIVARIADO: NUMERICAS")

resultados_numericas = {}
for col in NUMERICAS:
    media_si = df.loc[df["NEUMONIA"] == "SI", col].mean()
    media_no = df.loc[df["NEUMONIA"] == "NO", col].mean()
    mediana_si = df.loc[df["NEUMONIA"] == "SI", col].median()
    mediana_no = df.loc[df["NEUMONIA"] == "NO", col].median()
    dif_medias = media_si - media_no
    resultados_numericas[col] = {
        "media_SI": media_si,
        "media_NO": media_no,
        "mediana_SI": mediana_si,
        "mediana_NO": mediana_no,
        "dif_medias": dif_medias,
    }
    print(
        f"{col:20s} | media NEUMONIA=SI: {media_si:.2f}  | media NEUMONIA=NO: {media_no:.2f}  "
        f"| dif medias: {dif_medias:+.2f}  "
        f"| mediana SI: {mediana_si:.1f}  | mediana NO: {mediana_no:.1f}"
    )

# ---------------------------------------------------------------------------
# ANALISIS B - MULTIVARIADO (RandomForest + permutation_importance)
# ---------------------------------------------------------------------------
linea("ANALISIS B - MULTIVARIADO: preparando datos (transformacion en memoria)")

df_model = df.copy()

SI_NO_COLS = ["NEUMONIA"] + BINARIAS_SI_NO
for col in SI_NO_COLS:
    df_model[col] = df_model[col].map({"SI": 1, "NO": 0})

df_model["SEXO"] = df_model["SEXO"].map({"HOMBRE": 1, "MUJER": 0})
df_model["TIPO_PACIENTE"] = df_model["TIPO_PACIENTE"].map(
    {"HOSPITALIZADO": 1, "AMBULATORIO": 0}
)

assert df_model[PREDICTORAS_13 + ["NEUMONIA"]].isnull().sum().sum() == 0, (
    "Se encontraron nulos tras la transformacion en memoria"
)

X = df_model[PREDICTORAS_13]
y = df_model["NEUMONIA"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.30, stratify=y, random_state=RANDOM_STATE
)

print(f"Train: {X_train.shape[0]:,} filas | Test: {X_test.shape[0]:,} filas")
print(f"Tasa NEUMONIA=SI en train: {y_train.mean():.4%} | en test: {y_test.mean():.4%}")

linea("ANALISIS B - Entrenando RandomForestClassifier")

rf = RandomForestClassifier(
    random_state=RANDOM_STATE, class_weight="balanced", n_jobs=-1
)
rf.fit(X_train, y_train)

linea("ANALISIS B - permutation_importance (scoring=average_precision, n_repeats=10)")

perm = permutation_importance(
    rf,
    X_test,
    y_test,
    scoring="average_precision",
    n_repeats=10,
    random_state=RANDOM_STATE,
    n_jobs=-1,
)

resultados_perm = {}
orden_perm = np.argsort(perm.importances_mean)[::-1]
for idx in orden_perm:
    col = PREDICTORAS_13[idx]
    media = perm.importances_mean[idx]
    sd = perm.importances_std[idx]
    resultados_perm[col] = {"perm_mean": media, "perm_std": sd}
    print(f"{col:20s} | importancia permutacion: {media:+.5f} +/- {sd:.5f}")

# ---------------------------------------------------------------------------
# CONSOLIDACION
# ---------------------------------------------------------------------------
linea("TABLA CONSOLIDADA")

filas = []
for col in PREDICTORAS_13:
    if col in resultados_numericas:
        senal_univ = resultados_numericas[col]["dif_medias"]
        senal_desc = f"dif medias: {senal_univ:+.2f}"
        senal_abs_normalizada = None  # numericas no comparables directo con dif de tasa
    else:
        senal_univ = resultados_univariado[col]["dif_abs"]
        senal_desc = f"dif tasas: {senal_univ:+.4%}"

    perm_mean = resultados_perm[col]["perm_mean"]
    perm_std = resultados_perm[col]["perm_std"]

    filas.append(
        {
            "variable": col,
            "senal_univariada": senal_desc,
            "perm_importance_mean": perm_mean,
            "perm_importance_std": perm_std,
        }
    )

tabla = pd.DataFrame(filas).sort_values("perm_importance_mean", ascending=False)

# Umbrales operativos:
# - "importancia de permutacion no trivial": la media supera su propia
#   desviacion estandar (no se explica por ruido) Y supera 0.001.
# - "senal univariada clara" (binarias): razon de tasas >= 1.5x O
#   diferencia absoluta de tasas >= 2 puntos porcentuales.
# - "senal univariada clara" (numericas): se usa el mismo criterio que ya
#   aplica via permutacion (ambas numericas superan el umbral de permutacion
#   en este dataset), por lo que no se requiere un umbral adicional aqui.
UNIV_RAZON_UMBRAL = 1.5
UNIV_DIF_PP_UMBRAL = 0.02  # 2 puntos porcentuales


def perm_no_trivial(row):
    return (
        row["perm_importance_mean"] > row["perm_importance_std"]
        and row["perm_importance_mean"] > 0.001
    )


def univariada_clara(col):
    if col in resultados_numericas:
        return None  # no se define umbral propio; se apoya en permutacion
    r = resultados_univariado[col]
    return (r["razon"] >= UNIV_RAZON_UMBRAL) or (abs(r["dif_abs"]) >= UNIV_DIF_PP_UMBRAL)


def clasificar(row):
    col = row["variable"]
    if col == "TIPO_PACIENTE":
        return "RETENER (sospecha de leakage)"
    univ_clara = univariada_clara(col)
    perm_ok = perm_no_trivial(row)
    if univ_clara or perm_ok:
        return "RETENER"
    return "REVISAR"


tabla["univariada_clara"] = tabla["variable"].apply(univariada_clara)
tabla["perm_no_trivial"] = tabla.apply(perm_no_trivial, axis=1)
tabla["clasificacion_perm"] = tabla.apply(clasificar, axis=1)

pd.set_option("display.width", 160)
pd.set_option("display.max_colwidth", 40)
print(tabla.to_string(index=False))

tabla.to_csv(OUT_PATH, index=False)
print(f"\nTabla guardada en: {OUT_PATH}")

# ---------------------------------------------------------------------------
# RESUMEN FINAL
# ---------------------------------------------------------------------------
linea("RESUMEN: RETENER / REVISAR / SOSPECHA DE LEAKAGE")

print(
    "\n*** TIPO_PACIENTE ***\n"
    f"Importancia permutacion: {resultados_perm['TIPO_PACIENTE']['perm_mean']:+.5f} "
    f"+/- {resultados_perm['TIPO_PACIENTE']['perm_std']:.5f}  "
    f"(tasa NEUMONIA HOSPITALIZADO: {tasa_hosp:.4%} vs AMBULATORIO: {tasa_amb:.4%}, "
    f"razon {razon_tipo:.2f}x)\n"
    "ADVERTENCIA: este puntaje es sospechoso de FUGA TEMPORAL. Muchos pacientes son "
    "hospitalizados A CAUSA de la neumonia, por lo que TIPO_PACIENTE puede estar "
    "codificando el desenlace y no un antecedente. NO se interpreta como validacion "
    "de que la variable 'sirve' en sentido causal/predictivo temprano. "
    "CANDIDATA A EXCLUSION por posible data leakage — se documenta para decision "
    "del usuario, no se elimina en esta tarea."
)

retener = tabla[tabla["clasificacion_perm"] == "RETENER"]["variable"].tolist()
revisar = tabla[tabla["clasificacion_perm"] == "REVISAR"]["variable"].tolist()

print(f"\nRETENER (excluye TIPO_PACIENTE, reportado aparte arriba): {retener}")
print(f"REVISAR (debil en ambos analisis): {revisar}")
