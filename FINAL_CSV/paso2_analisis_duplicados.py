"""
Paso 2 — Análisis de duplicados
Verifica la integridad del archivo concatenado final comprobando que no
existen ID_REGISTRO repetidos.

Por diseño los dos pipelines son mutuamente excluyentes:
  NAC/RES == 22  →  ENTIDAD_NAC == "22" OR  ENTIDAD_RES == "22"
  UM == 22       →  ENTIDAD_UM  == "22" AND ENTIDAD_NAC != "22" AND ENTIDAD_RES != "22"

Un registro que cumple el segundo criterio no puede cumplir el primero,
por lo que la concatenación directa no debería producir duplicados.
Este script lo confirma o detecta cualquier anomalía.

Fuente  : garita/FINAL_CSV/COVID19MEXICO_entidad22_final.csv
Salida  : consola (métricas para el reporte)
"""

import gc
import os
import time

import pandas as pd
import psutil

BASE_DIR   = os.path.dirname(os.path.dirname(__file__))
INPUT_FILE = os.path.join(os.path.dirname(__file__),
                          "COVID19MEXICO_entidad22_final.csv")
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


def main():
    if not os.path.exists(INPUT_FILE):
        print(f"  [ERROR] No encontrado: {INPUT_FILE}")
        print("  Ejecuta primero paso1_concatenacion.py\n")
        return

    print(f"\n{'═' * 64}")
    print("  PASO 2 — ANÁLISIS DE DUPLICADOS  |  ENTIDAD 22  |  2020-2026")
    print(f"  Fuente  : {INPUT_FILE}")
    print(f"{'═' * 64}\n")

    total_lines  = count_lines(INPUT_FILE)
    total_rows   = 0
    n_duped      = 0
    seen_ids: set[str] = set()

    # Almacena los IDs duplicados para inspeccionarlos
    dup_ids: list[str] = []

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

        # Duplicados respecto a chunks anteriores
        mask_cross = chunk["ID_REGISTRO"].isin(seen_ids)
        cross_ids  = chunk.loc[mask_cross, "ID_REGISTRO"].tolist()
        dup_ids.extend(cross_ids)
        n_duped   += int(mask_cross.sum())

        # Duplicados internos del chunk
        mask_inner = chunk.duplicated(subset=["ID_REGISTRO"], keep="first")
        inner_ids  = chunk.loc[mask_inner, "ID_REGISTRO"].tolist()
        dup_ids.extend(inner_ids)
        n_duped   += int(mask_inner.sum())

        # Agrega al set solo los no-duplicados
        seen_ids.update(chunk.loc[~mask_cross & ~mask_inner, "ID_REGISTRO"])

        del chunk

        print(f"\r  {progress_bar(total_rows, total_lines)}", end="", flush=True)

    print()

    del reader
    del seen_ids
    gc.collect()

    elapsed   = time.time() - t0
    mem_after = memory_mb()
    pct_duped = 100 * n_duped / total_rows if total_rows else 0

    print(f"\n{'═' * 64}")
    print(f"  RESULTADO")
    print(f"  Total filas analizadas   : {total_rows:,}")
    print(f"  Duplicados encontrados   : {n_duped:,}  ({pct_duped:.4f}%)")
    print(f"  Filas únicas             : {total_rows - n_duped:,}")
    print(f"  Tiempo                   : {elapsed:.1f} s")
    print(f"  Memoria                  : {mem_after:.0f} MB  (delta: {mem_after - mem_before:+.0f} MB)")

    if n_duped == 0:
        print(f"\n  INTEGRIDAD: OK — sin duplicados, la unión es disjunta por diseño.")
    else:
        print(f"\n  ADVERTENCIA: se encontraron {n_duped:,} duplicados.")
        print(f"  IDs afectados (primeros 20): {dup_ids[:20]}")

    print(f"{'═' * 64}\n")


if __name__ == "__main__":
    main()
