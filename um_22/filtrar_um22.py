import os
import gc
import pandas as pd

INPUT_DIR = "/home/pol/Documentos/garita/CSV_DEDUPLICADOS"
OUTPUT_DIR = "/home/pol/Documentos/garita/CSV_FILTRADOS_um_22"
CHUNK_SIZE = 200_000  # filas por chunk

files = sorted(f for f in os.listdir(INPUT_DIR) if f.endswith(".csv"))

for filename in files:
    input_path = os.path.join(INPUT_DIR, filename)
    output_path = os.path.join(OUTPUT_DIR, filename)

    print(f"\nProcesando: {filename}")
    first_chunk = True
    total_in = 0
    total_out = 0

    try:
        reader = pd.read_csv(
            input_path,
            chunksize=CHUNK_SIZE,
            dtype=str,
            low_memory=False,
        )

        for chunk in reader:
            total_in += len(chunk)

            # Normaliza columnas relevantes (strip de espacios)
            for col in ("ENTIDAD_UM", "ENTIDAD_NAC", "ENTIDAD_RES"):
                chunk[col] = chunk[col].astype(str).str.strip()

            mask = (
                (chunk["ENTIDAD_UM"] == "22") &
                (chunk["ENTIDAD_NAC"] != "22") &
                (chunk["ENTIDAD_RES"] != "22")
            )

            filtered = chunk[mask]
            total_out += len(filtered)

            if not filtered.empty:
                filtered.to_csv(
                    output_path,
                    mode="a" if not first_chunk else "w",
                    index=False,
                    header=first_chunk,
                )
                first_chunk = False

            del chunk, filtered
            gc.collect()

        print(f"  Leídos: {total_in:,}  |  Filtrados: {total_out:,}  ->  {output_path}")

    except Exception as e:
        print(f"  ERROR en {filename}: {e}")

    gc.collect()

print("\nListo.")
