import pandas as pd

archivo_final = "CSV_FINAL/COVID19MEXICO_FINAL.csv"
archivo_foraneos = "paso5_foraneos_concatenado.csv"

print("Leyendo archivos...")
df_final = pd.read_csv(archivo_final, low_memory=False)
print(f"  {archivo_final}: {len(df_final):,} filas")

df_foraneos = pd.read_csv(archivo_foraneos, low_memory=False)
print(f"  {archivo_foraneos}: {len(df_foraneos):,} filas")

df_union = pd.concat([df_final, df_foraneos], ignore_index=True)
print(f"\nTotal antes de eliminar duplicados: {len(df_union):,} filas")

df_union.drop_duplicates(inplace=True)
print(f"Total después de eliminar duplicados: {len(df_union):,} filas")
print(f"Duplicados eliminados: {444067 - len(df_union):,}")

salida = "CSV_FINAL/COVID19MEXICO_FINAL.csv"
df_union.to_csv(salida, index=False)
print(f"\nArchivo guardado: {salida}")
