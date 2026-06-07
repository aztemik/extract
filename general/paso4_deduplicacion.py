"""
Paso 2 — Deduplicación por ID_REGISTRO
Conserva solo la primera aparición de cada ID_REGISTRO.
La deduplicación es global por archivo: se mantiene un set acumulado de IDs
vistos para detectar duplicados que aparezcan en chunks distintos.
Fuente  : garita/CSV_LIMPIOS/
Destino : garita/CSV_DEDUPLICADOS/
"""

import gc
import os
import time

import pandas as pd
import psutil

BASE_DIR   = os.path.dirname(os.path.dirname(__file__))
INPUT_DIR  = os.path.join(BASE_DIR, "CSV_LIMPIOS")
OUTPUT_DIR = os.path.join(BASE_DIR, "CSV_DEDUPLICADOS")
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


def process_file(year: int) -> tuple[int, int, int]:
    """Retorna (filas_originales, duplicados_eliminados, filas_finales)."""
    fname = f"COVID19MEXICO {year}.csv"
    src   = os.path.join(INPUT_DIR,  fname)
    dst   = os.path.join(OUTPUT_DIR, fname)

    if not os.path.exists(src):
        print(f"  [AVISO] No encontrado: {src}\n")
        return 0, 0, 0

    total_lines  = count_lines(src)
    total_rows   = 0
    n_duped      = 0
    n_final      = 0
    write_header = True

    # Set acumulado de IDs ya escritos — persiste entre chunks del mismo archivo
    seen_ids: set[str] = set()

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

        # 1. Duplicados contra IDs de chunks anteriores
        mask_cross = chunk["ID_REGISTRO"].isin(seen_ids)
        n_duped   += int(mask_cross.sum())
        chunk      = chunk[~mask_cross]

        # 2. Duplicados internos del chunk (conserva primera aparición)
        mask_inner = chunk.duplicated(subset=["ID_REGISTRO"], keep="first")
        n_duped   += int(mask_inner.sum())
        chunk      = chunk[~mask_inner]

        # Registrar los IDs nuevos para los chunks siguientes
        seen_ids.update(chunk["ID_REGISTRO"])

        n_final += len(chunk)

        mode = "w" if write_header else "a"
        chunk.to_csv(dst, mode=mode, header=write_header, index=False)
        write_header = False

        del chunk

        print(f"\r  {progress_bar(total_rows, total_lines)}", end="", flush=True)

    print()

    del reader
    del seen_ids
    gc.collect()

    elapsed   = time.time() - t0
    mem_after = memory_mb()

    print(f"  Archivo              : {fname}")
    print(f"  Filas originales     : {total_rows:,}")
    print(f"  Duplicados eliminados: {n_duped:,}")
    print(f"  Filas finales        : {n_final:,}")
    print(f"  Tiempo               : {elapsed:.1f} s")
    print(f"  Memoria              : {mem_after:.0f} MB  (delta: {mem_after - mem_before:+.0f} MB)\n")

    return total_rows, n_duped, n_final


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print(f"\n{'═' * 62}")
    print("  PASO 2 — DEDUPLICACIÓN  |  COVID-19 MÉXICO 2020-2026")
    print(f"  Fuente  : {INPUT_DIR}")
    print(f"  Destino : {OUTPUT_DIR}")
    print(f"  Chunks  : {CHUNKSIZE:,} filas / chunk")
    print(f"{'═' * 62}\n")

    grand_rows  = 0
    grand_duped = 0
    grand_final = 0

    for year in YEARS:
        print(f"── {year} {'─' * 53}")
        rows, duped, final = process_file(year)
        grand_rows  += rows
        grand_duped += duped
        grand_final += final

    pct_duped = 100 * grand_duped / grand_rows if grand_rows else 0

    print(f"{'═' * 62}")
    print(f"  RESUMEN GENERAL")
    print(f"  Total filas procesadas   : {grand_rows:,}")
    print(f"  Total duplicados elim.   : {grand_duped:,}  ({pct_duped:.3f}%)")
    print(f"  Total filas finales      : {grand_final:,}")
    print(f"  Archivos guardados en    : CSV_DEDUPLICADOS/")
    print(f"{'═' * 62}\n")


if __name__ == "__main__":
    main()
