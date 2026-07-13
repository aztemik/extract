"""
screening_sin_tipopaciente.py

Segunda corrida del screening de variables para NEUMONIA (COVID-19,
Queretaro). Objetivo: aislar el efecto de fuga temporal de TIPO_PACIENTE,
que en la primera corrida (screening_variables.py) domino la importancia
de permutacion (0.4056, ~9x la siguiente variable) por codificar el
desenlace (hospitalizado ~ ya tiene neumonia).

Este script NO modifica screening_variables.py ni neumonia_limpio.csv.
Reutiliza la misma metodologia: transformacion SI/NO -> 0/1 en memoria,
RandomForestClassifier(random_state=42, class_weight='balanced'), split
70/30 estratificado con la MISMA random_state (42) que la primera corrida,
y permutation_importance sobre el set de prueba con
scoring='average_precision', n_repeats=10.

Entrena DOS modelos sobre el MISMO split (mismos indices de train/test):
  MODELO A - 13 predictoras (replica de la primera corrida, en este entorno).
  MODELO B - 12 predictoras, excluyendo TIPO_PACIENTE.

Reporta para cada modelo: permutation_importance por variable, matriz de
confusion y metricas (Accuracy, Precision, Recall, F1) de la clase
NEUMONIA=SI (pos_label=1).

Salida: consola + tablas comparativas guardadas en screening_comparativo.csv
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    confusion_matrix,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)

RANDOM_STATE = 42
CSV_PATH = "datos_finales_csv/neumonia_limpio.csv"
OUT_PATH = "screening_comparativo.csv"

BINARIAS_SI_NO = [
    "DIABETES", "EPOC", "ASMA", "INMUSUPR", "HIPERTENSION",
    "CARDIOVASCULAR", "OBESIDAD", "RENAL_CRONICA", "TABAQUISMO",
]

PREDICTORAS_13 = [
    "EDAD", "SEXO", "DIABETES", "EPOC", "ASMA", "INMUSUPR",
    "HIPERTENSION", "CARDIOVASCULAR", "OBESIDAD", "RENAL_CRONICA",
    "TABAQUISMO", "TIPO_PACIENTE", "Días sin atención",
]
PREDICTORAS_12 = [c for c in PREDICTORAS_13 if c != "TIPO_PACIENTE"]


def linea(titulo):
    print("\n" + "=" * 78)
    print(titulo)
    print("=" * 78)


# ---------------------------------------------------------------------------
# Carga y transformacion en memoria (identica a screening_variables.py)
# ---------------------------------------------------------------------------
df = pd.read_csv(CSV_PATH)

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

# ---------------------------------------------------------------------------
# UN SOLO split 70/30 estratificado, misma random_state que la primera
# corrida -> mismos indices de train/test para A y B.
# ---------------------------------------------------------------------------
X_full = df_model[PREDICTORAS_13]
y = df_model["NEUMONIA"]

X_train_full, X_test_full, y_train, y_test = train_test_split(
    X_full, y, test_size=0.30, stratify=y, random_state=RANDOM_STATE
)

linea("SPLIT (comun a MODELO A y MODELO B)")
print(f"Train: {X_train_full.shape[0]:,} filas | Test: {X_test_full.shape[0]:,} filas")
print(f"Tasa NEUMONIA=SI en train: {y_train.mean():.4%} | en test: {y_test.mean():.4%}")


def entrenar_y_evaluar(nombre, predictoras):
    linea(f"{nombre} - predictoras: {predictoras}")

    X_train = X_train_full[predictoras]
    X_test = X_test_full[predictoras]

    rf = RandomForestClassifier(
        random_state=RANDOM_STATE, class_weight="balanced", n_jobs=-1
    )
    rf.fit(X_train, y_train)

    y_pred = rf.predict(X_test)

    cm = confusion_matrix(y_test, y_pred, labels=[0, 1])
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, pos_label=1)
    rec = recall_score(y_test, y_pred, pos_label=1)
    f1 = f1_score(y_test, y_pred, pos_label=1)

    print("\nMatriz de confusion (filas=real, columnas=predicho, orden [0,1]):")
    print(cm)
    print(f"\nMetricas clase NEUMONIA=SI (pos_label=1):")
    print(f"  Accuracy:  {acc:.4%}")
    print(f"  Precision: {prec:.4%}")
    print(f"  Recall:    {rec:.4%}")
    print(f"  F1-Score:  {f1:.4%}")

    print(f"\npermutation_importance (scoring=average_precision, n_repeats=10):")
    perm = permutation_importance(
        rf, X_test, y_test,
        scoring="average_precision", n_repeats=10,
        random_state=RANDOM_STATE, n_jobs=-1,
    )
    perm_dict = {}
    orden = np.argsort(perm.importances_mean)[::-1]
    for idx in orden:
        col = predictoras[idx]
        media = perm.importances_mean[idx]
        sd = perm.importances_std[idx]
        perm_dict[col] = {"perm_mean": media, "perm_std": sd}
        print(f"  {col:20s} | {media:+.5f} +/- {sd:.5f}")

    metricas = {"accuracy": acc, "precision": prec, "recall": rec, "f1": f1, "cm": cm}
    return perm_dict, metricas


perm_A, metricas_A = entrenar_y_evaluar("MODELO A (13 predictoras, con TIPO_PACIENTE)", PREDICTORAS_13)
perm_B, metricas_B = entrenar_y_evaluar("MODELO B (12 predictoras, SIN TIPO_PACIENTE)", PREDICTORAS_12)

# ---------------------------------------------------------------------------
# TABLA COMPARATIVA 1: importancia de permutacion A vs B
# ---------------------------------------------------------------------------
linea("TABLA COMPARATIVA: IMPORTANCIA DE PERMUTACION A vs B")

filas_perm = []
for col in PREDICTORAS_13:
    a_mean = perm_A[col]["perm_mean"] if col in perm_A else np.nan
    a_std = perm_A[col]["perm_std"] if col in perm_A else np.nan
    b_mean = perm_B[col]["perm_mean"] if col in perm_B else np.nan
    b_std = perm_B[col]["perm_std"] if col in perm_B else np.nan
    dif = b_mean - a_mean if col in perm_B else np.nan
    filas_perm.append({
        "variable": col,
        "perm_A_mean": a_mean,
        "perm_A_std": a_std,
        "perm_B_mean": b_mean,
        "perm_B_std": b_std,
        "diferencia_B_menos_A": dif,
    })

tabla_perm = pd.DataFrame(filas_perm).sort_values(
    "perm_B_mean", ascending=False, na_position="last"
)
pd.set_option("display.width", 160)
print(tabla_perm.to_string(index=False))

# ---------------------------------------------------------------------------
# TABLA COMPARATIVA 2: desempeño A vs B (clase NEUMONIA=SI)
# ---------------------------------------------------------------------------
linea("TABLA COMPARATIVA: DESEMPEÑO (clase NEUMONIA=SI) A vs B")

tabla_metricas = pd.DataFrame([
    {
        "metrica": "accuracy",
        "MODELO_A_con_tipo_paciente": metricas_A["accuracy"],
        "MODELO_B_sin_tipo_paciente": metricas_B["accuracy"],
        "diferencia_B_menos_A": metricas_B["accuracy"] - metricas_A["accuracy"],
    },
    {
        "metrica": "precision",
        "MODELO_A_con_tipo_paciente": metricas_A["precision"],
        "MODELO_B_sin_tipo_paciente": metricas_B["precision"],
        "diferencia_B_menos_A": metricas_B["precision"] - metricas_A["precision"],
    },
    {
        "metrica": "recall",
        "MODELO_A_con_tipo_paciente": metricas_A["recall"],
        "MODELO_B_sin_tipo_paciente": metricas_B["recall"],
        "diferencia_B_menos_A": metricas_B["recall"] - metricas_A["recall"],
    },
    {
        "metrica": "f1",
        "MODELO_A_con_tipo_paciente": metricas_A["f1"],
        "MODELO_B_sin_tipo_paciente": metricas_B["f1"],
        "diferencia_B_menos_A": metricas_B["f1"] - metricas_A["f1"],
    },
])
print(tabla_metricas.to_string(index=False))

print("\nMatriz de confusion MODELO A:")
print(metricas_A["cm"])
print("\nMatriz de confusion MODELO B:")
print(metricas_B["cm"])

# ---------------------------------------------------------------------------
# GUARDAR
# ---------------------------------------------------------------------------
with open(OUT_PATH, "w") as f:
    f.write("# Tabla comparativa de importancia de permutacion (A vs B)\n")
    tabla_perm.to_csv(f, index=False)
    f.write("\n# Tabla comparativa de desempeño clase NEUMONIA=SI (A vs B)\n")
    tabla_metricas.to_csv(f, index=False)

print(f"\nTablas guardadas en: {OUT_PATH}")

# ---------------------------------------------------------------------------
# LECTURA: comorbilidades que suben + caida de recall
# ---------------------------------------------------------------------------
linea("LECTURA: COMORBILIDADES QUE SUBEN AL QUITAR TIPO_PACIENTE")

comorbilidades = [c for c in PREDICTORAS_12 if c not in ("EDAD", "SEXO", "Días sin atención")]
subidas = []
for col in comorbilidades:
    a_mean = perm_A[col]["perm_mean"]
    b_mean = perm_B[col]["perm_mean"]
    subidas.append((col, a_mean, b_mean, b_mean - a_mean))
subidas.sort(key=lambda x: x[3], reverse=True)
for col, a_mean, b_mean, dif in subidas:
    print(f"  {col:16s} | A: {a_mean:+.5f}  ->  B: {b_mean:+.5f}  | subida: {dif:+.5f}")

linea("LECTURA: CAIDA DE RECALL NEUMONIA=SI DE A A B")
print(f"Recall MODELO A (con TIPO_PACIENTE): {metricas_A['recall']:.4%}")
print(f"Recall MODELO B (sin TIPO_PACIENTE): {metricas_B['recall']:.4%}")
print(f"Caida: {metricas_B['recall'] - metricas_A['recall']:+.4%}")
