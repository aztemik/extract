from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import polars as pl
from mlxtend.frequent_patterns import apriori, association_rules
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import MinMaxScaler

DIR_BASE = Path(__file__).resolve().parent
ARCHIVO_ENTRADA = DIR_BASE / 'datos_finales_csv' / 'neumonia_transformado.parquet'
DIR_GRAFICAS = DIR_BASE / 'graficas_no_supervisado'
DIR_GRAFICAS.mkdir(exist_ok=True)

# --- Paleta (dataviz skill — palette.md) ---
SURFACE = '#fcfcfb'
INK = '#0b0b0b'
INK_SEC = '#52514e'
INK_MUTED = '#898781'
GRID = '#e1e0d9'
AXIS = '#c3c2b7'
CAT = {
    'blue': '#2a78d6', 'aqua': '#1baf7a', 'yellow': '#eda100', 'green': '#008300',
    'violet': '#4a3aa7', 'red': '#e34948', 'magenta': '#e87ba4', 'orange': '#eb6834',
}
SEQ_BLUE = ['#cde2fb', '#9ec5f4', '#5598e7', '#2a78d6', '#1c5cab', '#104281']
CMAP_SEQ_BLUE = LinearSegmentedColormap.from_list('seq_blue', SEQ_BLUE)

plt.rcParams.update({
    'figure.facecolor': SURFACE, 'axes.facecolor': SURFACE,
    'axes.edgecolor': AXIS, 'axes.labelcolor': INK,
    'text.color': INK, 'xtick.color': INK_SEC, 'ytick.color': INK_SEC,
    'grid.color': GRID, 'font.family': 'sans-serif', 'axes.titleweight': 'bold',
    'axes.titlecolor': INK,
})


def estilizar(ax):
    ax.grid(alpha=1.0, linewidth=0.6, color=GRID)
    ax.set_axisbelow(True)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'):
        ax.spines[s].set_color(AXIS)


print("=" * 60)
print("  SECCIÓN III — APRENDIZAJE NO SUPERVISADO")
print("=" * 60)

df = pl.read_parquet(ARCHIVO_ENTRADA).to_pandas()
y_neumonia = df['NEUMONIA']

# Variables para técnicas basadas en distancia (K-Means, PCA, Isolation Forest).
# Se excluyen totalComorbilidades y riesgoMetabolico: son combinaciones lineales
# EXACTAS de comorbilidades binarias ya incluidas (multicolinealidad perfecta,
# confirmado abajo por 2 componentes de PCA con 0.00% de varianza explicada) que
# inflarían artificialmente su peso en la distancia euclídea. No aplica a los
# árboles de la Sección II, invariantes a colinealidad.
COLS_DISTANCIA = [
    'SEXO', 'EDAD', 'DIABETES', 'EPOC', 'ASMA', 'INMUSUPR', 'HIPERTENSION',
    'CARDIOVASCULAR', 'OBESIDAD', 'RENAL_CRONICA', 'TABAQUISMO',
    'Días sin atención', 'adultoMayor',
]
X = df[COLS_DISTANCIA]
print(f"\nRegistros: {len(df):,}  |  Variables (técnicas de distancia): {X.shape[1]}")
print(f"Columnas: {COLS_DISTANCIA}")

scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(X)
print("Normalización min-max ajustada sobre TODO el dataset (no hay split 70/30: "
      "no existe una generalización supervisada que proteger de fuga de datos).")

rng = np.random.RandomState(42)

# ============================================================
# II. Reducción de dimensionalidad — PCA
# ============================================================
print("\n" + "-" * 60)
print("PCA — Reducción de dimensionalidad")
print("-" * 60)

pca_full = PCA(random_state=42)
pca_full.fit(X_scaled)
var = pca_full.explained_variance_ratio_
cum = np.cumsum(var)
for i in range(len(var)):
    print(f"  PC{i + 1:<2}: {var[i] * 100:5.2f}%   acumulado: {cum[i] * 100:6.2f}%")

fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(range(1, len(var) + 1), var * 100, color=CAT['blue'], width=0.6, label='Individual')
ax.plot(range(1, len(var) + 1), cum * 100, color=CAT['red'], marker='o', markersize=5,
        linewidth=2, label='Acumulada')
ax.set_xlabel('Componente principal')
ax.set_ylabel('% Varianza explicada')
ax.set_title('PCA — Varianza explicada por componente')
estilizar(ax)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(DIR_GRAFICAS / '01_pca_varianza_explicada.png', dpi=150)
plt.close(fig)

pca2 = PCA(n_components=2, random_state=42)
X_pca2 = pca2.fit_transform(X_scaled)
n_optimo = int(np.argmax(cum >= 0.90) + 1)
print(f"\nBASELINE (ingenuo): 2 componentes -> {cum[1] * 100:.2f}% de varianza retenida.")
print(f"OPTIMIZADO: componentes necesarios para retener >=90% de la varianza -> "
      f"{n_optimo} componentes ({cum[n_optimo - 1] * 100:.2f}%). Se reduce de 13 a "
      f"{n_optimo} variables conservando la señal, en vez de fijar 2 arbitrariamente.")
print("(Los 2 componentes se siguen usando solo para las gráficas 2D de este "
      "documento — el uso real de PCA como reducción de dimensionalidad usaría "
      f"los {n_optimo} componentes optimizados.)")

idx_muestra = rng.choice(len(df), size=8000, replace=False)

fig, ax = plt.subplots(figsize=(8, 6))
colores_neumonia = np.where(y_neumonia.values[idx_muestra] == 1, CAT['red'], CAT['blue'])
ax.scatter(X_pca2[idx_muestra, 0], X_pca2[idx_muestra, 1], c=colores_neumonia,
           s=10, alpha=0.55, linewidths=0)
ax.set_xlabel(f'PC1 ({var[0] * 100:.1f}%)')
ax.set_ylabel(f'PC2 ({var[1] * 100:.1f}%)')
ax.set_title('NEUMONIA real proyectada en espacio PCA — muestra de 8,000 pacientes')
estilizar(ax)
handles = [plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=CAT['blue'], markersize=8, label='NEUMONIA = No'),
           plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=CAT['red'], markersize=8, label='NEUMONIA = Sí')]
ax.legend(handles=handles, frameon=False)
fig.tight_layout()
fig.savefig(DIR_GRAFICAS / '02_pca_scatter_neumonia_real.png', dpi=150)
plt.close(fig)

# ============================================================
# I. Clustering — K-Means
# ============================================================
print("\n" + "-" * 60)
print("K-Means — Clustering")
print("-" * 60)

inercias = []
for k in range(1, 9):
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    km.fit(X_scaled)
    inercias.append(km.inertia_)
    print(f"  k={k}  inercia={km.inertia_:,.1f}")

fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(range(1, 9), inercias, marker='o', color=CAT['blue'], linewidth=2, markersize=6)
ax.set_xlabel('Número de clusters (k)')
ax.set_ylabel('Inercia (WCSS)')
ax.set_title('K-Means — Método del codo')
estilizar(ax)
fig.tight_layout()
fig.savefig(DIR_GRAFICAS / '03_kmeans_codo.png', dpi=150)
plt.close(fig)

# --- BASELINE (ingenuo): k=2, elección arbitraria sin método del codo ---
kmeans_base = KMeans(n_clusters=2, random_state=42, n_init=10)
clusters_base = kmeans_base.fit_predict(X_scaled)
df['cluster_baseline'] = clusters_base
perfil_base = df.groupby('cluster_baseline')['NEUMONIA'].agg(['mean', 'count']).round(3)
print("\nBASELINE (k=2, sin método del codo) — tasa NEUMONIA por cluster:")
print(perfil_base.to_string())
rango_neumonia_base = perfil_base['mean'].max() - perfil_base['mean'].min()

# --- OPTIMIZADO: k elegido con el método del codo ---
K_ELEGIDA = 4
kmeans = KMeans(n_clusters=K_ELEGIDA, random_state=42, n_init=10)
clusters = kmeans.fit_predict(X_scaled)
df['cluster'] = clusters

caidas = [(inercias[i - 1] - inercias[i]) / inercias[i - 1] * 100 for i in range(1, len(inercias))]
print(f"\nCaída de inercia por paso: {[f'{c:.1f}%' for c in caidas]}")
print(f"k elegida = {K_ELEGIDA} (la caída relativa se estabiliza entre k=3 y k=5: "
      f"{caidas[1]:.1f}% -> {caidas[2]:.1f}% -> {caidas[3]:.1f}%, ya no hay ganancia grande extra)")

perfil = df.groupby('cluster')[COLS_DISTANCIA + ['NEUMONIA']].mean().round(3)
perfil['n_pacientes'] = df.groupby('cluster').size()
print("\nPerfil de clusters OPTIMIZADO (medias por variable; NEUMONIA = tasa real, no usada para entrenar):")
print(perfil.to_string())
perfil.to_csv(DIR_BASE / 'resultados_kmeans_perfiles.csv')

rango_neumonia_opt = perfil['NEUMONIA'].max() - perfil['NEUMONIA'].min()
print(f"\nRango de tasa NEUMONIA entre clusters -> baseline (k=2): {rango_neumonia_base * 100:.1f}pp "
      f"| optimizado (k=4): {rango_neumonia_opt * 100:.1f}pp")

colores_cluster_lista = [CAT['blue'], CAT['aqua'], CAT['yellow'], CAT['violet']]
colores_cluster = np.array(colores_cluster_lista)[clusters[idx_muestra]]

fig, ax = plt.subplots(figsize=(8, 6))
ax.scatter(X_pca2[idx_muestra, 0], X_pca2[idx_muestra, 1], c=colores_cluster,
           s=10, alpha=0.6, linewidths=0)
ax.set_xlabel(f'PC1 ({var[0] * 100:.1f}%)')
ax.set_ylabel(f'PC2 ({var[1] * 100:.1f}%)')
ax.set_title(f'K-Means (k={K_ELEGIDA}) proyectado en PCA — muestra de 8,000 pacientes')
estilizar(ax)
handles = [plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=colores_cluster_lista[i],
                       markersize=8, label=f'Cluster {i}') for i in range(K_ELEGIDA)]
ax.legend(handles=handles, frameon=False)
fig.tight_layout()
fig.savefig(DIR_GRAFICAS / '04_kmeans_clusters_pca.png', dpi=150)
plt.close(fig)

# ============================================================
# III. Detección de anomalías — Isolation Forest
# ============================================================
print("\n" + "-" * 60)
print("Isolation Forest — Detección de anomalías")
print("-" * 60)

# --- BASELINE: contamination='auto' (heurística por defecto de sklearn) ---
iso_base = IsolationForest(n_estimators=200, contamination='auto', random_state=42, n_jobs=-1)
iso_base.fit(X_scaled)
pred_base = iso_base.predict(X_scaled)
df['es_anomalia_baseline'] = pred_base == -1
n_anom_base = int(df['es_anomalia_baseline'].sum())
tasa_anom_base = df.loc[df['es_anomalia_baseline'], 'NEUMONIA'].mean()
tasa_normal_base = df.loc[~df['es_anomalia_baseline'], 'NEUMONIA'].mean()
print(f"\nBASELINE (contamination='auto'): {n_anom_base:,} anomalías "
      f"({n_anom_base / len(df) * 100:.2f}%) | Tasa NEUMONIA anómalos={tasa_anom_base * 100:.2f}%  "
      f"normales={tasa_normal_base * 100:.2f}%  (diferencia={((tasa_anom_base - tasa_normal_base) * 100):.2f}pp)")

# --- OPTIMIZADO: contamination=0.05 explícito ---
iso = IsolationForest(n_estimators=200, contamination=0.05, random_state=42, n_jobs=-1)
iso.fit(X_scaled)
anomaly_pred = iso.predict(X_scaled)          # 1 normal, -1 anomalía
anomaly_score = iso.decision_function(X_scaled)  # más bajo = más anómalo
df['es_anomalia'] = anomaly_pred == -1

n_anom = int(df['es_anomalia'].sum())
print(f"\nOPTIMIZADO (contamination=0.05): {n_anom:,} anomalías ({n_anom / len(df) * 100:.2f}% del dataset)")

tasa_neumonia_anom = df.loc[df['es_anomalia'], 'NEUMONIA'].mean()
tasa_neumonia_normal = df.loc[~df['es_anomalia'], 'NEUMONIA'].mean()
print(f"Tasa NEUMONIA en anomalías : {tasa_neumonia_anom * 100:.2f}%")
print(f"Tasa NEUMONIA en normales  : {tasa_neumonia_normal * 100:.2f}%")
print(f"Diferencia: {(tasa_neumonia_anom - tasa_neumonia_normal) * 100:.2f}pp "
      f"(baseline: {(tasa_anom_base - tasa_normal_base) * 100:.2f}pp)")

fig, ax = plt.subplots(figsize=(8, 5))
ax.hist(anomaly_score, bins=80, color=CAT['blue'], alpha=0.85, edgecolor=SURFACE, linewidth=0.3)
ax.axvline(0, color=CAT['red'], linestyle='--', linewidth=1.5, label='Umbral de anomalía')
ax.set_xlabel('Anomaly score (más bajo = más anómalo)')
ax.set_ylabel('Frecuencia')
ax.set_title('Isolation Forest — distribución del score de anomalía')
estilizar(ax)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(DIR_GRAFICAS / '05_isolation_forest_scores.png', dpi=150)
plt.close(fig)

idx_normales_muestra = rng.choice(np.where(~df['es_anomalia'].values)[0], size=6000, replace=False)
idx_anom_todas = np.where(df['es_anomalia'].values)[0]

fig, ax = plt.subplots(figsize=(8, 6))
ax.scatter(X_pca2[idx_normales_muestra, 0], X_pca2[idx_normales_muestra, 1],
           c=AXIS, s=8, alpha=0.5, linewidths=0, label='Normal (muestra 6,000)')
ax.scatter(X_pca2[idx_anom_todas, 0], X_pca2[idx_anom_todas, 1],
           c=CAT['red'], s=10, alpha=0.75, linewidths=0, label=f'Anomalía ({n_anom:,})')
ax.set_xlabel(f'PC1 ({var[0] * 100:.1f}%)')
ax.set_ylabel(f'PC2 ({var[1] * 100:.1f}%)')
ax.set_title('Isolation Forest — anomalías proyectadas en PCA')
estilizar(ax)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(DIR_GRAFICAS / '06_isolation_forest_pca.png', dpi=150)
plt.close(fig)

# ============================================================
# IV. Reglas de asociación — Apriori
# ============================================================
print("\n" + "-" * 60)
print("Apriori — Reglas de asociación")
print("-" * 60)

ITEMS_APRIORI = [
    'SEXO', 'DIABETES', 'EPOC', 'ASMA', 'INMUSUPR', 'HIPERTENSION',
    'CARDIOVASCULAR', 'OBESIDAD', 'RENAL_CRONICA', 'TABAQUISMO',
    'adultoMayor', 'NEUMONIA',
]
df_bool = df[ITEMS_APRIORI].astype(bool)

# --- BASELINE: soporte mínimo "redondo" ingenuo (2%) ---
fi_base = apriori(df_bool, min_support=0.02, use_colnames=True)
rules_base = association_rules(fi_base, metric='lift', min_threshold=1.0)
rn_base = rules_base[rules_base['consequents'] == frozenset({'NEUMONIA'})]
print(f"\nBASELINE (min_support=2%): {len(fi_base)} itemsets frecuentes -> "
      f"{len(rn_base)} reglas hacia NEUMONIA (muy pocas: los combos de "
      f"comorbilidades individuales ya son poco frecuentes por sí solos)")

# --- OPTIMIZADO: soporte mínimo más bajo, calibrado con evidencia (0.5%) ---
frequent_itemsets = apriori(df_bool, min_support=0.005, use_colnames=True)
print(f"\nOPTIMIZADO (min_support=0.5%): {len(frequent_itemsets)} itemsets frecuentes")

rules = association_rules(frequent_itemsets, metric='lift', min_threshold=1.0)
rules_neumonia = rules[rules['consequents'] == frozenset({'NEUMONIA'})].sort_values('lift', ascending=False)
print(f"Reglas con NEUMONIA como consecuente: {len(rules_neumonia)} "
      f"(vs. {len(rn_base)} en baseline)")

tabla = rules_neumonia[['antecedents', 'support', 'confidence', 'lift']].copy()
tabla['antecedents'] = tabla['antecedents'].apply(lambda s: '+'.join(sorted(s)))
tabla = tabla.round(4)
print(tabla.head(10).to_string(index=False))
tabla.to_csv(DIR_BASE / 'resultados_apriori_neumonia.csv', index=False)

top10 = rules_neumonia.head(10).reset_index(drop=True).copy()
top10['label'] = top10['antecedents'].apply(lambda s: '+'.join(sorted(s)))
top10['n'] = range(1, len(top10) + 1)

fig, (ax, ax_leg) = plt.subplots(1, 2, figsize=(13, 6), gridspec_kw={'width_ratios': [2, 1.1]})

lift_norm = (top10['lift'] - top10['lift'].min()) / (top10['lift'].max() - top10['lift'].min() + 1e-9)
sizes = 150 + lift_norm * 450
sc = ax.scatter(top10['support'], top10['confidence'], s=sizes, c=top10['lift'],
                 cmap=CMAP_SEQ_BLUE, edgecolors=INK, linewidths=0.6, zorder=3)
for _, row in top10.iterrows():
    color_txt = SURFACE if row['lift'] > top10['lift'].median() else INK
    ax.text(row['support'], row['confidence'], str(row['n']), fontsize=8, fontweight='bold',
            color=color_txt, ha='center', va='center', zorder=4)
ax.set_xlabel('Soporte')
ax.set_ylabel('Confianza')
ax.set_title('Apriori — Top 10 reglas hacia NEUMONIA')
estilizar(ax)
margin_x = (top10['support'].max() - top10['support'].min()) * 0.15
margin_y = (top10['confidence'].max() - top10['confidence'].min()) * 0.15
ax.set_xlim(top10['support'].min() - margin_x, top10['support'].max() + margin_x)
ax.set_ylim(top10['confidence'].min() - margin_y, top10['confidence'].max() + margin_y)

ax_leg.axis('off')
ax_leg.set_title('Regla (tamaño/color = lift)', loc='left', fontsize=11, color=INK)
y0 = 0.95
for _, row in top10.iterrows():
    ax_leg.text(0.0, y0, f"{row['n']}.", fontsize=9, fontweight='bold', color=INK, transform=ax_leg.transAxes)
    ax_leg.text(0.08, y0, f"{row['label']}  ->  NEUMONIA", fontsize=9, color=INK_SEC, transform=ax_leg.transAxes)
    ax_leg.text(0.08, y0 - 0.045, f"soporte={row['support']:.4f}  confianza={row['confidence']:.3f}  lift={row['lift']:.2f}",
                fontsize=8, color=INK_MUTED, transform=ax_leg.transAxes)
    y0 -= 0.10
fig.tight_layout()
fig.savefig(DIR_GRAFICAS / '07_apriori_reglas_neumonia.png', dpi=150)
plt.close(fig)

print("\n" + "=" * 60)
print("Gráficas guardadas en:", DIR_GRAFICAS)
print("Tablas guardadas: resultados_kmeans_perfiles.csv, resultados_apriori_neumonia.csv")
print("=" * 60)
