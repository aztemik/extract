from pathlib import Path

import polars as pl

DIR_BASE = Path(__file__).resolve().parent
ARCHIVO_ENTRADA = DIR_BASE / 'datos_finales_csv' / 'neumonia_limpio.csv'
ARCHIVO_SALIDA  = DIR_BASE / 'datos_finales_csv' / 'neumonia_transformado.parquet'

# Columnas SI/NO -> 1/0 (incluye la variable objetivo NEUMONIA)
COLS_SI_NO = [
    'NEUMONIA', 'DIABETES', 'EPOC', 'ASMA', 'INMUSUPR', 'HIPERTENSION',
    'CARDIOVASCULAR', 'OBESIDAD', 'RENAL_CRONICA', 'TABAQUISMO',
]

# Comorbilidades que entran a totalComorbilidades (Proceso General.pdf, Paso 5)
COLS_COMORBILIDADES = [
    'DIABETES', 'EPOC', 'ASMA', 'INMUSUPR', 'HIPERTENSION',
    'CARDIOVASCULAR', 'OBESIDAD', 'RENAL_CRONICA',
]

# Comorbilidades que entran a riesgoMetabolico (Proceso General.pdf, Paso 5)
COLS_RIESGO_METABOLICO = ['DIABETES', 'HIPERTENSION', 'OBESIDAD']

print("=" * 55)
print("  TRANSFORMACIÓN DE DATOS — Predicción de Neumonía")
print("=" * 55)

df = pl.read_csv(ARCHIVO_ENTRADA)
print(f"\nRegistros cargados        : {df.height:>10,}")
print(f"Columnas cargadas         : {df.width:>10,}")

# --- Decisión 4: TIPO_PACIENTE se excluye (fuga de datos) ---
df = df.drop('TIPO_PACIENTE')
print("Columna descartada        : TIPO_PACIENTE (fuga de datos, ver producto2_brief.md)")

# --- I.a) Convertir variables a binario ---
df = df.with_columns(
    [pl.col(c).replace({'SI': 1, 'NO': 0}).cast(pl.Int8) for c in COLS_SI_NO]
    + [pl.col('SEXO').replace({'HOMBRE': 1, 'MUJER': 0}).cast(pl.Int8)]
)
print(f"I.a) Binarizadas           : {len(COLS_SI_NO) + 1} columnas (SI/NO -> 1/0, SEXO -> 1/0)")

# --- I.c) Crear variables con sumas de valores de variables ---
df = df.with_columns(
    pl.sum_horizontal(COLS_COMORBILIDADES).cast(pl.Int8).alias('totalComorbilidades'),
    pl.sum_horizontal(COLS_RIESGO_METABOLICO).cast(pl.Int8).alias('riesgoMetabolico'),
)
print("I.c) Creadas               : totalComorbilidades (0-8), riesgoMetabolico (0-3)")

# --- I.d) Crear columna para interpretar datos ---
df = df.with_columns(
    (pl.col('EDAD') >= 60).cast(pl.Int8).alias('adultoMayor')
)
print("I.d) Creada                : adultoMayor (EDAD >= 60 -> 1/0)")

# Nota: I.b (normalización min-max) NO se aplica en este script.
# Se ajusta (fit) solo con X_train, después de la división 70/30.
# Ver producto2_brief.md -> I. Preparación de la data -> b) Escalar variables.

# --- Resumen final ---
print(f"\n{'─'*55}")
print(f"Registros finales          : {df.height:>10,}")
print(f"Columnas finales           : {df.width:>10,}")
print(f"Columnas                   : {df.columns}")

print("\nDistribución variable objetivo (NEUMONIA):")
for val, cnt in df['NEUMONIA'].value_counts().sort('NEUMONIA').iter_rows():
    print(f"  {val}: {cnt:>8,}  ({cnt/df.height*100:.1f}%)")

print("\nDistribución adultoMayor:")
for val, cnt in df['adultoMayor'].value_counts().sort('adultoMayor').iter_rows():
    print(f"  {val}: {cnt:>8,}  ({cnt/df.height*100:.1f}%)")

print("\ntotalComorbilidades — describe:")
print(df['totalComorbilidades'].describe())

print("\nriesgoMetabolico — describe:")
print(df['riesgoMetabolico'].describe())

# --- Guardar ---
df.write_parquet(ARCHIVO_SALIDA)
print(f"\nArchivo guardado: {ARCHIVO_SALIDA}")
print("=" * 55)
