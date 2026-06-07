import pandas as pd
import glob
import os

carpeta = "CSV_FORANEOS"
patron = os.path.join(carpeta, "COVID19MEXICO *.csv")

archivos = sorted(glob.glob(patron))
print(f"Archivos encontrados: {len(archivos)}")
for a in archivos:
    print(f"  {a}")

dataframes = []
for archivo in archivos:
    df = pd.read_csv(archivo, low_memory=False)
    print(f"  {os.path.basename(archivo)}: {len(df):,} filas")
    dataframes.append(df)

df_total = pd.concat(dataframes, ignore_index=True)
print(f"\nTotal antes de eliminar duplicados: {len(df_total):,} filas")

df_total.drop_duplicates(inplace=True)
print(f"Total después de eliminar duplicados: {len(df_total):,} filas")

salida = "paso5_foraneos_concatenado.csv"
df_total.to_csv(salida, index=False)
print(f"\nArchivo guardado: {salida}")
