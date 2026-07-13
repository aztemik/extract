from pathlib import Path

import polars as pl
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import MinMaxScaler
from sklearn.tree import DecisionTreeClassifier

DIR_BASE = Path(__file__).resolve().parent
ARCHIVO_ENTRADA = DIR_BASE / 'datos_finales_csv' / 'neumonia_transformado.parquet'
ARCHIVO_RESULTADOS = DIR_BASE / 'resultados_entrenamiento.csv'

# I.b) Variables numéricas continuas que se normalizan (min-max)
COLS_NUMERICAS = ['EDAD', 'Días sin atención', 'totalComorbilidades', 'riesgoMetabolico']

print("=" * 60)
print("  ENTRENAMIENTO Y EVALUACIÓN — 3 algoritmos supervisados")
print("=" * 60)

df = pl.read_parquet(ARCHIVO_ENTRADA).to_pandas()
X = df.drop(columns=['NEUMONIA'])
y = df['NEUMONIA']

print(f"\nRegistros totales : {len(df):>10,}")
print(f"Predictoras (X)   : {X.shape[1]:>10,} columnas -> {list(X.columns)}")

# --- Paso 7: División 70/30 estratificada ---
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.30, stratify=y, random_state=42
)
print(f"\nEntrenamiento (70%): {len(X_train):>10,} registros")
print(f"Prueba (30%)        : {len(X_test):>10,} registros")
print(f"Casos NEUMONIA=1 en prueba: {(y_test == 1).sum():,}")

# --- Paso 8 / I.b: Normalización min-max — fit SOLO con X_train ---
scaler = MinMaxScaler()
X_train = X_train.copy()
X_test = X_test.copy()
X_train[COLS_NUMERICAS] = scaler.fit_transform(X_train[COLS_NUMERICAS])
X_test[COLS_NUMERICAS] = scaler.transform(X_test[COLS_NUMERICAS])
print(f"\nNormalización min-max aplicada sobre: {COLS_NUMERICAS}")
print("(scaler ajustado solo con X_train, aplicado igual a X_test)")

resultados = []


def evaluar(nombre, etapa, modelo, mostrar_importancia=False):
    modelo.fit(X_train, y_train)
    y_pred = modelo.predict(X_test)

    tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)

    print(f"\n--- {nombre} [{etapa}] ---")
    print(f"Matriz de confusión -> TP={tp}  TN={tn}  FP={fp}  FN={fn}")
    print(f"Accuracy={acc:.4f}  Precision={prec:.4f}  Recall={rec:.4f}  F1={f1:.4f}")

    if mostrar_importancia and hasattr(modelo, 'feature_importances_'):
        importancias = sorted(
            zip(X_train.columns, modelo.feature_importances_),
            key=lambda t: t[1], reverse=True,
        )
        print("Top 5 feature_importances_:")
        for col, imp in importancias[:5]:
            print(f"  {col:<20}: {imp:.4f}")

    resultados.append({
        'algoritmo': nombre, 'etapa': etapa,
        'TP': tp, 'TN': tn, 'FP': fp, 'FN': fn,
        'accuracy': round(acc, 4), 'precision': round(prec, 4),
        'recall': round(rec, 4), 'f1': round(f1, 4),
    })
    return modelo


# ============================================================
# 1) Árbol de Decisión
# ============================================================
evaluar('Arbol de Decision', 'baseline',
        DecisionTreeClassifier(random_state=42))

evaluar('Arbol de Decision', 'optimizado',
        DecisionTreeClassifier(random_state=42, class_weight='balanced', max_depth=12),
        mostrar_importancia=True)

# ============================================================
# 2) Random Forest
# ============================================================
evaluar('Random Forest', 'baseline',
        RandomForestClassifier(random_state=42, n_jobs=-1))

evaluar('Random Forest', 'optimizado',
        RandomForestClassifier(random_state=42, n_jobs=-1,
                                class_weight='balanced', n_estimators=300, max_depth=20),
        mostrar_importancia=True)

# ============================================================
# 3) KNN
# ============================================================
evaluar('KNN', 'baseline',
        KNeighborsClassifier(n_jobs=-1))  # n_neighbors=5 (default)

evaluar('KNN', 'optimizado',
        KNeighborsClassifier(n_neighbors=25, weights='distance', n_jobs=-1))

# --- Guardar tabla de resultados ---
pl.DataFrame(resultados).write_csv(ARCHIVO_RESULTADOS)
print(f"\nResultados guardados en: {ARCHIVO_RESULTADOS}")
print("=" * 60)
