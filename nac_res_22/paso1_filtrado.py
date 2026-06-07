"""
Paso 1 — Filtrado por entidad
Conserva solo registros donde ENTIDAD_NAC == "22" OR ENTIDAD_RES == "22".
Fuente  : garita/CSV_DEDUPLICADOS/
Destino : garita/CSV_FILTRADOS/
"""

import gc
import os
import time

import pandas as pd
import psutil

BASE_DIR   = os.path.dirname(os.path.dirname(__file__))
INPUT_DIR  = os.path.join(BASE_DIR, "CSV_DEDUPLICADOS")
OUTPUT_DIR = os.path.join(BASE_DIR, "CSV_FILTRADOS_nac_res_22")
YEARS      = [2020, 2021, 2022, 2023, 2024, 2025, 2026]
CHUNKSIZE  = 50_000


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


def process_file(year: int) -> tuple[int, int, int, int]:
    """Retorna (filas_entrada, n_nac, n_res, filas_filtradas)."""
    fname = f"COVID19MEXICO {year}.csv"
    src   = os.path.join(INPUT_DIR,  fname)
    dst   = os.path.join(OUTPUT_DIR, fname)

    if not os.path.exists(src):
        print(f"  [AVISO] No encontrado: {src}\n")
        return 0, 0, 0, 0

    total_lines  = count_lines(src)
    total_rows   = 0
    n_nac        = 0
    n_res        = 0
    n_kept       = 0
    write_header = True

    t0         = time.time()
    mem_before = memory_mb()

    reader = pd.read_csv(
        src,
        chunksize=CHUNKSIZE,
        dtype=str,
        keep_default_na=False,
    )

    for chunk in reader:
        total_rows += len(chunk)

        mask_nac = chunk["ENTIDAD_NAC"].str.strip() == "22"
        mask_res = chunk["ENTIDAD_RES"].str.strip() == "22"
        mask     = mask_nac | mask_res

        n_nac  += int(mask_nac.sum())
        n_res  += int(mask_res.sum())

        chunk   = chunk[mask]
        n_kept += len(chunk)

        if len(chunk) > 0:
            mode = "w" if write_header else "a"
            chunk.to_csv(dst, mode=mode, header=write_header, index=False)
            write_header = False

        del chunk

        print(f"\r  {progress_bar(total_rows, total_lines)}", end="", flush=True)

    print()

    del reader
    gc.collect()

    elapsed      = time.time() - t0
    mem_after    = memory_mb()
    n_eliminated = total_rows - n_kept
    pct_kept     = 100 * n_kept / total_rows if total_rows else 0

    print(f"  Archivo           : {fname}")
    print(f"  Filas de entrada  : {total_rows:,}")
    print(f"  Filas eliminadas  : {n_eliminated:,}")
    print(f"  ENTIDAD_NAC == 22 : {n_nac:,}")
    print(f"  ENTIDAD_RES == 22 : {n_res:,}")
    print(f"  Filas que pasaron : {n_kept:,}  ({pct_kept:.2f}%)")
    print(f"  Tiempo            : {elapsed:.1f} s")
    print(f"  Memoria           : {mem_after:.0f} MB  (delta: {mem_after - mem_before:+.0f} MB)\n")

    return total_rows, n_nac, n_res, n_kept


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print(f"\n{'═' * 62}")
    print("  PASO 1 — FILTRADO POR ENTIDAD  |  COVID-19 MÉXICO 2020-2026")
    print(f"  Criterio: ENTIDAD_NAC == '22'  OR  ENTIDAD_RES == '22'")
    print(f"  Fuente  : {INPUT_DIR}")
    print(f"  Destino : {OUTPUT_DIR}")
    print(f"  Chunks  : {CHUNKSIZE:,} filas / chunk")
    print(f"{'═' * 62}\n")

    grand_input = 0
    grand_nac   = 0
    grand_res   = 0
    grand_kept  = 0

    for year in YEARS:
        print(f"── {year} {'─' * 53}")
        rows_in, n_nac, n_res, rows_kept = process_file(year)
        grand_input += rows_in
        grand_nac   += n_nac
        grand_res   += n_res
        grand_kept  += rows_kept

    pct = 100 * grand_kept / grand_input if grand_input else 0

    print(f"{'═' * 62}")
    print(f"  RESUMEN GENERAL")
    print(f"  Total filas de entrada   : {grand_input:,}")
    print(f"  Total filas eliminadas   : {grand_input - grand_kept:,}")
    print(f"  Total ENTIDAD_NAC == 22  : {grand_nac:,}")
    print(f"  Total ENTIDAD_RES == 22  : {grand_res:,}")
    print(f"  Total filas que pasaron  : {grand_kept:,}  ({pct:.2f}%)")
    print(f"  Archivos guardados en    : CSV_FILTRADOS/")
    print(f"{'═' * 62}\n")


if __name__ == "__main__":
    main()
