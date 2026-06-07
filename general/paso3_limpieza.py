"""
Paso 1 — Limpieza de FECHA_DEF
Sustituye valores compuestos solo de dígitos 9 y guiones (ej. "9999-99-99")
por "NA". No elimina filas. Procesa un archivo a la vez por chunks.
Fuente  : garita/CSV_NORMALIZADOS/
Destino : garita/CSV_LIMPIOS/
"""

import gc
import os
import time

import pandas as pd
import psutil

BASE_DIR   = os.path.dirname(os.path.dirname(__file__))
INPUT_DIR  = os.path.join(BASE_DIR, "CSV_NORMALIZADOS")
OUTPUT_DIR = os.path.join(BASE_DIR, "CSV_LIMPIOS")
YEARS      = [2020, 2021, 2022, 2023, 2024, 2025, 2026]
CHUNKSIZE  = 50_000

FECHA_NINES_RE = r"^[9-]+$"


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


def process_file(year: int) -> tuple[int, int]:
    """Retorna (total_filas, total_reemplazos)."""
    fname = f"COVID19MEXICO {year}.csv"
    src   = os.path.join(INPUT_DIR,  fname)
    dst   = os.path.join(OUTPUT_DIR, fname)

    if not os.path.exists(src):
        print(f"  [AVISO] No encontrado: {src}\n")
        return 0, 0

    total_lines   = count_lines(src)
    n_replaced    = 0
    total_rows    = 0
    write_header  = True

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

        # Detectar celdas que sean solo 9s y guiones
        mask = chunk["FECHA_DEF"].str.strip().str.contains(
            FECHA_NINES_RE, regex=True, na=False
        )
        n_replaced += int(mask.sum())
        chunk.loc[mask, "FECHA_DEF"] = "NA"

        mode = "w" if write_header else "a"
        chunk.to_csv(dst, mode=mode, header=write_header, index=False)
        write_header = False

        del chunk

        print(f"\r  {progress_bar(total_rows, total_lines)}", end="", flush=True)

    print()

    del reader
    gc.collect()

    elapsed   = time.time() - t0
    mem_after = memory_mb()

    print(f"  Archivo            : {fname}")
    print(f"  Filas totales      : {total_rows:,}")
    print(f"  Valores reemplazados (FECHA_DEF → NA) : {n_replaced:,}")
    print(f"  Tiempo             : {elapsed:.1f} s")
    print(f"  Memoria            : {mem_after:.0f} MB  (delta: {mem_after - mem_before:+.0f} MB)\n")

    return total_rows, n_replaced


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print(f"\n{'═' * 62}")
    print("  PASO 1 — LIMPIEZA FECHA_DEF  |  COVID-19 MÉXICO 2020-2026")
    print(f"  Fuente  : {INPUT_DIR}")
    print(f"  Destino : {OUTPUT_DIR}")
    print(f"  Chunks  : {CHUNKSIZE:,} filas / chunk")
    print(f"{'═' * 62}\n")

    grand_rows     = 0
    grand_replaced = 0

    for year in YEARS:
        print(f"── {year} {'─' * 53}")
        rows, replaced = process_file(year)
        grand_rows     += rows
        grand_replaced += replaced

    print(f"{'═' * 62}")
    print(f"  RESUMEN GENERAL")
    print(f"  Total filas procesadas      : {grand_rows:,}")
    print(f"  Total valores reemplazados  : {grand_replaced:,}")
    pct = 100 * grand_replaced / grand_rows if grand_rows else 0
    print(f"  Porcentaje de FECHA_DEF→NA  : {pct:.2f}%")
    print(f"  Archivos guardados en       : CSV_LIMPIOS/")
    print(f"{'═' * 62}\n")


if __name__ == "__main__":
    main()
