import pandas as pd

ARCHIVO_ENTRADA = 'datos_finales_csv/COVID19_QRO_producto_final_TEXT_corregido.csv'
ARCHIVO_SALIDA  = 'datos_finales_csv/neumonia_limpio.csv'

# Columnas seleccionadas en la etapa 2 (Selección de datos)
COLUMNAS = [
    'NEUMONIA',           # Variable objetivo
    'EDAD',               # Demográfica
    'SEXO',               # Demográfica
    'DIABETES',           # Comorbilidad
    'EPOC',               # Comorbilidad
    'ASMA',               # Comorbilidad
    'INMUSUPR',           # Comorbilidad
    'HIPERTENSION',       # Comorbilidad
    'CARDIOVASCULAR',     # Comorbilidad
    'OBESIDAD',           # Comorbilidad
    'RENAL_CRONICA',      # Comorbilidad
    'TABAQUISMO',         # Comorbilidad
    'TIPO_PACIENTE',      # Ambulatorio / Hospitalizado
    'Días sin atención',  # Días entre síntomas e ingreso
]

# Valores no informativos (97=NO APLICA, 98=SE IGNORA, 99=NO ESPECIFICADO)
VALORES_NO_INFORMATIVOS = ['NO APLICA', 'SE IGNORA', 'NO ESPECIFICADO']

# Columnas de texto donde buscar valores no informativos
COLS_TEXTO = [
    'NEUMONIA', 'SEXO', 'DIABETES', 'EPOC', 'ASMA', 'INMUSUPR',
    'HIPERTENSION', 'CARDIOVASCULAR', 'OBESIDAD', 'RENAL_CRONICA',
    'TABAQUISMO', 'TIPO_PACIENTE'
]

print("=" * 55)
print("  LIMPIEZA DE DATOS — Predicción de Neumonía")
print("=" * 55)

# --- Carga ---
df = pd.read_csv(ARCHIVO_ENTRADA, usecols=COLUMNAS)
total_inicial = len(df)
print(f"\nRegistros cargados        : {total_inicial:>10,}")

# --- Paso 1: eliminar valores no informativos en columnas de texto ---
mask_no_info = df[COLS_TEXTO].isin(VALORES_NO_INFORMATIVOS).any(axis=1)
eliminados_no_info = mask_no_info.sum()
df = df[~mask_no_info].copy()
print(f"Eliminados (NO APLICA/etc): {eliminados_no_info:>10,}")

# Detalle por columna para trazabilidad
print("  Detalle por columna:")
for col in COLS_TEXTO:
    original = pd.read_csv(ARCHIVO_ENTRADA, usecols=[col])[col]
    n = original.isin(VALORES_NO_INFORMATIVOS).sum()
    if n > 0:
        print(f"    {col:<20}: {n:,}")

# --- Paso 2: convertir 'Días sin atención' a numérico (puede llegar como texto 'null') ---
df['Días sin atención'] = pd.to_numeric(df['Días sin atención'], errors='coerce')

# --- Paso 3: eliminar nulos ---
antes_nulos = len(df)
df = df.dropna()
eliminados_nulos = antes_nulos - len(df)
print(f"Eliminados (nulos)        : {eliminados_nulos:>10,}")

# --- Paso 4: duplicados ---
# No se eliminan duplicados en este punto. Al reducir de 44 a 14 columnas,
# distintos pacientes pueden compartir el mismo perfil (misma edad, sexo y
# comorbilidades). Eso no es un error de captura — son pacientes reales.
# La revisión de duplicados debe hacerse sobre el dataset completo (44 cols),
# no sobre el subconjunto reducido.
eliminados_dup = 0
print(f"Duplicados                : omitido (ver nota en script)")

# --- Paso 5: atípicos en EDAD (> 110 años) ---
antes_edad = len(df)
df = df[df['EDAD'] <= 110]
eliminados_edad = antes_edad - len(df)
print(f"Eliminados (EDAD > 110)   : {eliminados_edad:>10,}")

# --- Paso 6: atípicos en Días sin atención (> 30 días) ---
antes_dias = len(df)
df = df[df['Días sin atención'] <= 30]
eliminados_dias = antes_dias - len(df)
print(f"Eliminados (Días > 30)    : {eliminados_dias:>10,}")

# --- Resumen final ---
total_final = len(df)
total_eliminado = total_inicial - total_final
pct = total_eliminado / total_inicial * 100

print(f"\n{'─'*55}")
print(f"Registros originales      : {total_inicial:>10,}")
print(f"Registros finales         : {total_final:>10,}")
print(f"Total eliminados          : {total_eliminado:>10,}  ({pct:.1f}%)")
print(f"{'─'*55}")

print("\nDistribución variable objetivo (NEUMONIA):")
dist = df['NEUMONIA'].value_counts()
for val, cnt in dist.items():
    print(f"  {val:<6}: {cnt:>8,}  ({cnt/total_final*100:.1f}%)")

print("\nRango EDAD (tras limpieza):")
print(f"  Min: {int(df['EDAD'].min())}   Max: {int(df['EDAD'].max())}   "
      f"Media: {df['EDAD'].mean():.1f}")

print("\nRango Días sin atención (tras limpieza):")
print(f"  Min: {int(df['Días sin atención'].min())}   "
      f"Max: {int(df['Días sin atención'].max())}   "
      f"Media: {df['Días sin atención'].mean():.1f}")

# --- Guardar ---
df.to_csv(ARCHIVO_SALIDA, index=False)
print(f"\nArchivo guardado: {ARCHIVO_SALIDA}")
print("=" * 55)
