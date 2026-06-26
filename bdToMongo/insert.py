import csv
import sys
from datetime import datetime
from pathlib import Path
from connection import collection

CSV_PATH   = Path(__file__).parent.parent / "producto1" / "14_MUNICIPIO_RES_COMPLETO_DIAS.csv"
BATCH_SIZE = 1000

# Columnas que se convierten a datetime
# FECHA_DEF tiene tres estados:
#   fecha válida → datetime  |  "NA" (no murió) → se conserva como "NA"  |  "" (faltante) → None
DATE_COLS = {"FECHA_INGRESO", "FECHA_SINTOMAS"}

# EDAD siempre tiene valor entero
INT_COLS = {"EDAD"}

# Columnas derivadas: entero o None cuando el CSV dice "null"
NULLABLE_INT_COLS = {"Días sin atención", "Días contagio", "Días atención"}


def parse_fecha_def(s: str):
    if not s:
        return None
    if s == "NA":
        return "NA"
    return datetime.strptime(s, "%Y-%m-%d")


def parse_row(row: dict) -> dict:
    doc = {}
    for col, val in row.items():
        if col in DATE_COLS:
            doc[col] = datetime.strptime(val, "%Y-%m-%d")
        elif col == "FECHA_DEF":
            doc[col] = parse_fecha_def(val)
        elif col in INT_COLS:
            doc[col] = int(val)
        elif col in NULLABLE_INT_COLS:
            doc[col] = None if val == "null" else int(val)
        else:
            doc[col] = val
    return doc


def main():
    existing = collection.count_documents({})
    if existing:
        print(f"AVISO: la colección '{collection.name}' ya tiene {existing:,} documentos.")
        resp = input("¿Continuar e insertar de todas formas? [s/N]: ").strip().lower()
        if resp != "s":
            print("Cancelado.")
            sys.exit(0)

    print(f"Conectado a: {collection.database.client.HOST}:{collection.database.client.PORT}")
    print(f"Base de datos: {collection.database.name}  |  Colección: {collection.name}")
    print(f"Leyendo: {CSV_PATH}\n")

    batch = []
    total = 0

    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            batch.append(parse_row(row))
            if len(batch) == BATCH_SIZE:
                collection.insert_many(batch, ordered=False)
                total += len(batch)
                batch = []
                print(f"\r  {total:,} / 443,837 registros insertados...", end="", flush=True)

        if batch:
            collection.insert_many(batch, ordered=False)
            total += len(batch)

    print(f"\r  {total:,} registros insertados correctamente.          ")
    print(f"\nTotal documentos en la colección: {collection.count_documents({}):,}")


if __name__ == "__main__":
    main()
