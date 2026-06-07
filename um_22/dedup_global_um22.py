"""
Deduplicación global por ID_REGISTRO — Filtro UM==22
Lee los 7 archivos de CSV_FILTRADOS_um_22/ en orden cronológico,
los concatena y elimina duplicados cross-año conservando la primera
aparición (año más antiguo) de cada ID_REGISTRO.
Fuente  : garita/CSV_FILTRADOS_um_22/
Destino : garita/CSVs_FINAL_um_22/COVID19MEXICO_um22_dedup.csv
"""

import gc
import os
import time

import pandas as pd
import psutil

BASE_DIR    = os.path.dirname(os.path.dirname(__file__))
INPUT_DIR   = os.path.join(BASE_DIR, "CSV_FILTRADOS_um_22")
OUTPUT_DIR  = os.path.join(BASE_DIR, "CSVs_FINAL_um_22")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "COVID19MEXICO_um22_dedup.csv")
CHUNKSIZE   = 50_000

TEACHER = {2020: 1208, 2021: 1755, 2022: 1255, 2023: 604,
           2024: 413,  2025: 233,  2026: 12}


def memory_mb() -> float:
    return psutil.Process(os.getpid()).memory_info().rss / 1024 / 1024


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    files = sorted(f for f in os.listdir(INPUT_DIR) if f.endswith(".csv"))

    print(f"\n{'═' * 64}")
    print("  DEDUP GLOBAL — UM==22 (NAC!=22 AND RES!=22)  |  2020-2026")
    print(f"  Fuente  : {INPUT_DIR}")
    print(f"  Destino : {OUTPUT_FILE}")
    print(f"{'═' * 64}\n")

    t0          = time.time()
    mem_before  = memory_mb()
    seen_ids: set[str] = set()
    write_header = True

    total_in    = 0
    total_duped = 0
    total_out   = 0

    # Contadores por año: antes y después de dedup
    pre_counts  = {}
    post_counts = {}

    for filename in files:
        year = int(filename.split()[-1].replace(".csv", ""))
        path = os.path.join(INPUT_DIR, filename)

        year_in = year_out = year_duped = 0

        reader = pd.read_csv(path, chunksize=CHUNKSIZE, dtype=str,
                             keep_default_na=False)
        for chunk in reader:
            year_in   += len(chunk)
            total_in  += len(chunk)

            mask_cross  = chunk["ID_REGISTRO"].isin(seen_ids)
            year_duped += int(mask_cross.sum())
            chunk       = chunk[~mask_cross]

            mask_inner  = chunk.duplicated(subset=["ID_REGISTRO"], keep="first")
            year_duped += int(mask_inner.sum())
            chunk       = chunk[~mask_inner]

            seen_ids.update(chunk["ID_REGISTRO"])

            year_out  += len(chunk)
            total_out += len(chunk)

            if len(chunk) > 0:
                chunk.to_csv(OUTPUT_FILE,
                             mode="w" if write_header else "a",
                             header=write_header,
                             index=False)
                write_header = False

            del chunk
            gc.collect()

        total_duped       += year_duped
        pre_counts[year]   = year_in
        post_counts[year]  = year_out
        print(f"  {year}  entrada: {year_in:>5,}  "
              f"duplicados: {year_duped:>4,}  salida: {year_out:>5,}")

    del seen_ids
    gc.collect()

    elapsed   = time.time() - t0
    mem_after = memory_mb()

    print(f"\n{'─' * 64}")
    print(f"  {'TOTAL':<6}  entrada: {total_in:>5,}  "
          f"duplicados: {total_duped:>4,}  salida: {total_out:>5,}")
    print(f"  Tiempo   : {elapsed:.1f} s")
    print(f"  Memoria  : {mem_after:.0f} MB  (delta: {mem_after - mem_before:+.0f} MB)")
    print(f"  Archivo  : {OUTPUT_FILE}")

    print(f"\n{'─' * 64}")
    print(f"  {'Año':<6} {'Pre-dedup':>10} {'Post-dedup':>11} "
          f"{'Maestro':>9} {'Dif':>8}")
    print(f"  {'─'*6} {'─'*10} {'─'*11} {'─'*9} {'─'*8}")
    sum_post = sum_teacher = 0
    for year in sorted(pre_counts):
        post = post_counts[year]
        tch  = TEACHER[year]
        diff = post - tch
        sum_post    += post
        sum_teacher += tch
        diff_str = f"{diff:+,}"
        print(f"  {year:<6} {pre_counts[year]:>10,} {post:>11,} "
              f"{tch:>9,} {diff_str:>8}")
    print(f"  {'─'*6} {'─'*10} {'─'*11} {'─'*9} {'─'*8}")
    diff_total = sum_post - sum_teacher
    print(f"  {'TOTAL':<6} {total_in:>10,} {sum_post:>11,} "
          f"{sum_teacher:>9,} {diff_total:>+8,}")
    print(f"{'═' * 64}\n")


if __name__ == "__main__":
    main()
