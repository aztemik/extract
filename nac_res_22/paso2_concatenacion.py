"""
Paso 2 — Concatenación de archivos filtrados
Lee los 7 CSV filtrados por entidad 22 uno a la vez y los concatena en un
único archivo, manteniendo el orden cronológico 2020 → 2026.
Fuente  : garita/CSV_FILTRADOS_nac_res_22/
Destino : garita/CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_concat.csv
"""

import gc
import os
import time

import pandas as pd
import psutil

BASE_DIR    = os.path.dirname(os.path.dirname(__file__))
INPUT_DIR   = os.path.join(BASE_DIR, "CSV_FILTRADOS_nac_res_22")
OUTPUT_DIR  = os.path.join(BASE_DIR, "CSVs_FINAL_nac_res_22")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "COVID19MEXICO_nac_res_22_concat.csv")
YEARS       = [2020, 2021, 2022, 2023, 2024, 2025, 2026]
CHUNKSIZE   = 50_000


def memory_mb() -> float:
    return psutil.Process(os.getpid()).memory_info().rss / 1024 / 1024


def count_lines(filepath: str) -> int:
    with open(filepath, encoding="utf-8", errors="replace") as f:
        return sum(1 for _ in f) - 1


def progress_bar(current: int, total: int, width: int = 40) -> str:
    filled = int(width * current / total) if total else 0
    bar = "█" * filled + "░" * (width - filled)
    pct = 100 * current / total if total else 0
    return f"[{bar}] {pct:5.1f}%  ({current:,}/{total:,} filas)"


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print(f"\n{'═' * 62}")
    print("  PASO 2 — CONCATENACIÓN  |  NAC/RES 22  |  2020-2026")
    print(f"  Fuente  : {INPUT_DIR}")
    print(f"  Destino : {OUTPUT_FILE}")
    print(f"  Chunks  : {CHUNKSIZE:,} filas / chunk")
    print(f"{'═' * 62}\n")

    grand_input  = 0
    write_header = True

    t0 = time.time()

    for year in YEARS:
        fname = f"COVID19MEXICO {year}.csv"
        src   = os.path.join(INPUT_DIR, fname)

        if not os.path.exists(src):
            print(f"  [AVISO] No encontrado: {src}\n")
            continue

        total_lines = count_lines(src)
        rows_in     = 0
        mem_before  = memory_mb()

        reader = pd.read_csv(
            src,
            chunksize=CHUNKSIZE,
            dtype=str,
            keep_default_na=False,
        )

        for chunk in reader:
            rows_in += len(chunk)

            if len(chunk) > 0:
                mode = "w" if write_header else "a"
                chunk.to_csv(OUTPUT_FILE, mode=mode, header=write_header, index=False)
                write_header = False

            del chunk

            print(f"\r  [{year}] {progress_bar(rows_in, total_lines)}", end="", flush=True)

        print()

        del reader
        gc.collect()

        mem_after    = memory_mb()
        grand_input += rows_in

        print(f"  Archivo        : {fname}")
        print(f"  Filas leídas   : {rows_in:,}")
        print(f"  Memoria        : {mem_after:.0f} MB  (delta: {mem_after - mem_before:+.0f} MB)\n")

    elapsed = time.time() - t0

    print(f"{'═' * 62}")
    print(f"  RESUMEN FINAL")
    print(f"  Total filas concatenadas : {grand_input:,}")
    print(f"  Tiempo total             : {elapsed:.1f} s")
    print(f"  Archivo generado         : {OUTPUT_FILE}")
    print(f"{'═' * 62}\n")


if __name__ == "__main__":
    main()
