"""
Paso 3 — Deduplicación global por ID_REGISTRO
Lee el archivo concatenado y conserva solo la primera aparición de cada
ID_REGISTRO, detectando duplicados cross-año que puedan existir tras la
concatenación de los 7 archivos filtrados.
Fuente  : garita/CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_concat.csv
Destino : garita/CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_dedup.csv
"""

import gc
import os
import time

import pandas as pd
import psutil

BASE_DIR     = os.path.dirname(os.path.dirname(__file__))
OUTPUT_DIR   = os.path.join(BASE_DIR, "CSVs_FINAL_nac_res_22")
INPUT_FILE   = os.path.join(OUTPUT_DIR, "COVID19MEXICO_nac_res_22_concat.csv")
OUTPUT_FILE  = os.path.join(OUTPUT_DIR, "COVID19MEXICO_nac_res_22_dedup.csv")
CHUNKSIZE    = 50_000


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
    if not os.path.exists(INPUT_FILE):
        print(f"  [ERROR] Archivo de entrada no encontrado: {INPUT_FILE}")
        print("  Ejecuta primero paso2_concatenacion.py\n")
        return

    print(f"\n{'═' * 62}")
    print("  PASO 3 — DEDUPLICACIÓN GLOBAL  |  NAC/RES 22  |  2020-2026")
    print(f"  Fuente  : {INPUT_FILE}")
    print(f"  Destino : {OUTPUT_FILE}")
    print(f"  Chunks  : {CHUNKSIZE:,} filas / chunk")
    print(f"{'═' * 62}\n")

    total_lines  = count_lines(INPUT_FILE)
    total_rows   = 0
    n_duped      = 0
    n_final      = 0
    write_header = True

    seen_ids: set[str] = set()

    t0         = time.time()
    mem_before = memory_mb()

    reader = pd.read_csv(
        INPUT_FILE,
        chunksize=CHUNKSIZE,
        dtype=str,
        keep_default_na=False,
    )

    for chunk in reader:
        total_rows += len(chunk)

        # 1. Duplicados contra IDs de chunks anteriores
        mask_cross = chunk["ID_REGISTRO"].isin(seen_ids)
        n_duped   += int(mask_cross.sum())
        chunk      = chunk[~mask_cross]

        # 2. Duplicados internos del chunk (conserva primera aparición)
        mask_inner = chunk.duplicated(subset=["ID_REGISTRO"], keep="first")
        n_duped   += int(mask_inner.sum())
        chunk      = chunk[~mask_inner]

        seen_ids.update(chunk["ID_REGISTRO"])
        n_final += len(chunk)

        if len(chunk) > 0:
            mode = "w" if write_header else "a"
            chunk.to_csv(OUTPUT_FILE, mode=mode, header=write_header, index=False)
            write_header = False

        del chunk

        print(f"\r  {progress_bar(total_rows, total_lines)}", end="", flush=True)

    print()

    del reader
    del seen_ids
    gc.collect()

    elapsed   = time.time() - t0
    mem_after = memory_mb()
    pct_duped = 100 * n_duped / total_rows if total_rows else 0

    print(f"{'═' * 62}")
    print(f"  RESUMEN FINAL")
    print(f"  Filas de entrada         : {total_rows:,}")
    print(f"  Duplicados eliminados    : {n_duped:,}  ({pct_duped:.3f}%)")
    print(f"  Filas en archivo final   : {n_final:,}")
    print(f"  Tiempo                   : {elapsed:.1f} s")
    print(f"  Memoria                  : {mem_after:.0f} MB  (delta: {mem_after - mem_before:+.0f} MB)")
    print(f"  Archivo generado         : {OUTPUT_FILE}")
    print(f"{'═' * 62}\n")


if __name__ == "__main__":
    main()
