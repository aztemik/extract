"""
Paso 1 — Concatenación de archivos finales
Une los dos pipelines de filtrado de la entidad 22 en un único CSV:
  - NAC/RES: pacientes nacidos o residentes en Querétaro (438,357 registros)
  - UM==22:  pacientes foráneos atendidos en UM de Querétaro (5,480 registros)

Por diseño no hay solapamiento entre ambos conjuntos:
  el filtro UM==22 excluye explícitamente NAC==22 y RES==22.

Fuentes : garita/CSVs_FINAL_nac_res_22/COVID19MEXICO_nac_res_22_dedup.csv
          garita/CSVs_FINAL_um_22/COVID19MEXICO_um22_dedup.csv
Destino : garita/FINAL_CSV/COVID19MEXICO_entidad22_final.csv
"""

import gc
import os
import time

import pandas as pd
import psutil

BASE_DIR    = os.path.dirname(os.path.dirname(__file__))
OUTPUT_DIR  = os.path.dirname(__file__)
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "COVID19MEXICO_entidad22_final.csv")

SOURCES = [
    {
        "label": "NAC/RES == 22",
        "path": os.path.join(BASE_DIR, "CSVs_FINAL_nac_res_22",
                             "COVID19MEXICO_nac_res_22_dedup.csv"),
    },
    {
        "label": "UM == 22 (foráneos)",
        "path": os.path.join(BASE_DIR, "CSVs_FINAL_um_22",
                             "COVID19MEXICO_um22_dedup.csv"),
    },
]

CHUNKSIZE = 50_000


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
    print(f"\n{'═' * 64}")
    print("  PASO 1 — CONCATENACIÓN FINAL  |  ENTIDAD 22  |  2020-2026")
    print(f"  Destino : {OUTPUT_FILE}")
    print(f"{'═' * 64}\n")

    t0           = time.time()
    write_header = True
    grand_total  = 0
    results      = []

    for source in SOURCES:
        label = source["label"]
        path  = source["path"]

        if not os.path.exists(path):
            print(f"  [ERROR] No encontrado: {path}\n")
            continue

        total_lines = count_lines(path)
        rows_in     = 0
        mem_before  = memory_mb()

        reader = pd.read_csv(
            path,
            chunksize=CHUNKSIZE,
            dtype=str,
            keep_default_na=False,
        )

        for chunk in reader:
            rows_in += len(chunk)

            mode = "w" if write_header else "a"
            chunk.to_csv(OUTPUT_FILE, mode=mode, header=write_header, index=False)
            write_header = False

            del chunk

            print(f"\r  [{label}] {progress_bar(rows_in, total_lines)}",
                  end="", flush=True)

        print()

        del reader
        gc.collect()

        mem_after   = memory_mb()
        grand_total += rows_in
        results.append((label, rows_in))

        print(f"  Fuente    : {os.path.basename(path)}")
        print(f"  Filas     : {rows_in:,}")
        print(f"  Memoria   : {mem_after:.0f} MB  (delta: {mem_after - mem_before:+.0f} MB)\n")

    elapsed = time.time() - t0

    print(f"{'═' * 64}")
    print(f"  RESUMEN")
    for label, n in results:
        print(f"  {label:<25} : {n:>8,} filas")
    print(f"  {'─' * 40}")
    print(f"  {'TOTAL':<25} : {grand_total:>8,} filas")
    print(f"  Tiempo                    : {elapsed:.1f} s")
    print(f"  Archivo generado          : {OUTPUT_FILE}")
    print(f"{'═' * 64}\n")


if __name__ == "__main__":
    main()
