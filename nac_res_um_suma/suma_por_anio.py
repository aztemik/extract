"""
Suma por año — Entidad 22 (Querétaro) COVID-19 México (2020–2026)

Combina los resultados de los dos pipelines de filtrado para la entidad 22:
  1. NAC/RES == 22 : CSV_FILTRADOS_nac_res_22/  (pre-dedup cross-año, por archivo)
  2. UM == 22      : CSV_FILTRADOS_um_22/        (pre-dedup cross-año, por archivo)

Produce también el total post-dedup de cada pipeline (tomado de los archivos
finales deduplicados) para obtener la suma limpia comparable con el maestro.
"""

import os
import gc
import pandas as pd

BASE_DIR        = os.path.dirname(os.path.dirname(__file__))
DIR_NAC_RES     = os.path.join(BASE_DIR, "CSV_FILTRADOS_nac_res_22")
DIR_UM          = os.path.join(BASE_DIR, "CSV_FILTRADOS_um_22")
FILE_NAC_RES_DD = os.path.join(BASE_DIR, "CSVs_FINAL_nac_res_22",
                                "COVID19MEXICO_nac_res_22_dedup.csv")
FILE_UM_DD      = os.path.join(BASE_DIR, "CSVs_FINAL_um_22",
                                "COVID19MEXICO_um22_dedup.csv")

YEARS = [2020, 2021, 2022, 2023, 2024, 2025, 2026]

TEACHER_NAC_RES = {2020: 73339, 2021: 165589, 2022: 141268,
                   2023: 41400, 2024: 9911,   2025: 5998,  2026: 852}
TEACHER_UM      = {2020: 1208,  2021: 1755,   2022: 1255,
                   2023: 604,   2024: 413,     2025: 233,   2026: 12}
TEACHER_SUMA    = {2020: 74547, 2021: 167344, 2022: 142523,
                   2023: 42004, 2024: 10324,  2025: 6231,  2026: 864}


def count_file_rows(path: str) -> int:
    """Cuenta filas de datos (excluye encabezado)."""
    n = 0
    reader = pd.read_csv(path, chunksize=50_000, dtype=str, low_memory=False)
    for chunk in reader:
        n += len(chunk)
        del chunk
    gc.collect()
    return n


def count_dedup_total(path: str) -> int:
    return count_file_rows(path)


def main():
    print(f"\n{'═' * 70}")
    print("  SUMA POR AÑO — Entidad 22  |  NAC/RES==22 + UM==22  |  2020-2026")
    print(f"{'═' * 70}\n")

    # ── 1. Conteo pre-dedup por archivo (un archivo por año) ──────────────────
    nac_res_pre = {}
    um_pre      = {}

    for year in YEARS:
        filename = f"COVID19MEXICO {year}.csv"

        path_nr = os.path.join(DIR_NAC_RES, filename)
        nac_res_pre[year] = count_file_rows(path_nr)

        path_um = os.path.join(DIR_UM, filename)
        um_pre[year] = count_file_rows(path_um)

    # ── 2. Totales post-dedup de cada pipeline ────────────────────────────────
    nac_res_post_total = count_dedup_total(FILE_NAC_RES_DD)
    um_post_total      = count_dedup_total(FILE_UM_DD)

    # ── 3. Suma pre-dedup por año ─────────────────────────────────────────────
    print(f"  {'─'*68}")
    print(f"  {'Año':<6} {'NAC/RES':>9} {'UM==22':>8} {'SUMA':>8}  "
          f"{'Maestro':>9}  {'Dif':>8}")
    print(f"  {'─'*68}")

    suma_pre    = {}
    total_nr    = total_um = total_suma = total_teacher = 0

    for year in YEARS:
        nr  = nac_res_pre[year]
        um  = um_pre[year]
        s   = nr + um
        tch = TEACHER_SUMA[year]
        dif = s - tch
        suma_pre[year] = s
        total_nr      += nr
        total_um      += um
        total_suma    += s
        total_teacher += tch
        print(f"  {year:<6} {nr:>9,} {um:>8,} {s:>8,}  {tch:>9,}  {dif:>+8,}")

    print(f"  {'─'*68}")
    dif_total = total_suma - total_teacher
    print(f"  {'TOTAL':<6} {total_nr:>9,} {total_um:>8,} {total_suma:>8,}  "
          f"{total_teacher:>9,}  {dif_total:>+8,}")

    # ── 4. Suma post-dedup (totales globales) ─────────────────────────────────
    suma_post_total = nac_res_post_total + um_post_total
    print(f"\n  {'─'*68}")
    print(f"  Totales post-dedup cross-año")
    print(f"  {'─'*68}")
    print(f"  NAC/RES post-dedup : {nac_res_post_total:>9,}")
    print(f"  UM==22  post-dedup : {um_post_total:>9,}")
    print(f"  SUMA    post-dedup : {suma_post_total:>9,}  "
          f"maestro: {sum(TEACHER_SUMA.values()):,}  "
          f"dif: {suma_post_total - sum(TEACHER_SUMA.values()):+,}")

    # ── 5. Desglose de la diferencia pre-dedup ────────────────────────────────
    dups_nr = total_nr - nac_res_post_total
    dups_um = total_um - um_post_total
    print(f"\n  {'─'*68}")
    print(f"  Desglose de la diferencia pre-dedup (+{dif_total:,})")
    print(f"  {'─'*68}")
    print(f"  Dups cross-año NAC/RES : {dups_nr:>6,}")
    print(f"  Dups cross-año UM==22  : {dups_um:>6,}")
    print(f"  Total dups             : {dups_nr + dups_um:>6,}  (= diferencia total)")
    print(f"{'═' * 70}\n")


if __name__ == "__main__":
    main()
