"""
Análisis de encabezados de archivos COVID-19 México (2020-2026).
Lee únicamente la primera fila de cada CSV para no consumir memoria.
"""

import csv
import os
from difflib import SequenceMatcher
from itertools import combinations

# ── Configuración ──────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
CSV_DIR = os.path.join(BASE_DIR, "CSV_ORIGINALES")
YEARS = [2020, 2021, 2022, 2023, 2024, 2025, 2026]
FILES = {year: os.path.join(CSV_DIR, f"COVID19MEXICO {year}.csv") for year in YEARS}
OUTPUT_REPORT = os.path.join(os.path.dirname(__file__), "reporte_encabezados.csv")
SIMILARITY_THRESHOLD = 0.7  # mínimo para considerar columnas "posiblemente renombradas"


# ── Funciones de lectura eficiente ─────────────────────────────────────────────

def read_headers(filepath: str) -> list[str]:
    """Lee solo la primera fila del CSV sin cargar el resto en memoria."""
    with open(filepath, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        return [col.strip().strip('"') for col in next(reader)]


def count_rows(filepath: str) -> int:
    """Cuenta líneas del archivo de forma eficiente (sin cargar todo en memoria).
    Descuenta 1 para excluir el encabezado."""
    with open(filepath, encoding="utf-8", errors="replace") as f:
        count = sum(1 for _ in f)
    return count - 1  # excluye encabezado


# ── Análisis de similitud ──────────────────────────────────────────────────────

def similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def find_possible_renames(headers_by_year: dict) -> list[dict]:
    """
    Detecta columnas que aparecen en algunos archivos con nombres similares
    pero no idénticos. Solo compara columnas que NO son comunes a todos.
    """
    all_cols: set[str] = set()
    for cols in headers_by_year.values():
        all_cols.update(cols)

    common = set.intersection(*[set(c) for c in headers_by_year.values()])
    non_common = sorted(all_cols - common)

    # Agrupar columnas no-comunes por similitud
    visited: set[str] = set()
    rename_groups: list[dict] = []

    for a, b in combinations(non_common, 2):
        if a in visited and b in visited:
            continue
        score = similarity(a, b)
        if score >= SIMILARITY_THRESHOLD and a != b:
            years_a = [y for y, cols in headers_by_year.items() if a in cols]
            years_b = [y for y, cols in headers_by_year.items() if b in cols]
            # Solo reportar si NO se solapan en los mismos archivos
            if set(years_a).isdisjoint(set(years_b)):
                rename_groups.append({
                    "col_a": a, "years_a": years_a,
                    "col_b": b, "years_b": years_b,
                    "similitud": round(score, 3),
                })
                visited.add(a)
                visited.add(b)

    return rename_groups


# ── Generación de reporte CSV (matriz) ────────────────────────────────────────

def write_matrix_report(all_cols: list[str], headers_by_year: dict, filepath: str):
    year_labels = [str(y) for y in YEARS]
    with open(filepath, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["COLUMNA"] + year_labels)
        for col in all_cols:
            row = [col] + [1 if col in headers_by_year[y] else 0 for y in YEARS]
            writer.writerow(row)


# ── Impresión de resumen ───────────────────────────────────────────────────────

def print_summary(
    headers_by_year: dict,
    rows_by_year: dict,
    common_cols: list[str],
    partial_cols: dict,
    rename_candidates: list[dict],
):
    sep = "─" * 70

    print(f"\n{'═' * 70}")
    print("  ANÁLISIS DE ENCABEZADOS — COVID-19 MÉXICO (2020-2026)")
    print(f"{'═' * 70}\n")

    # Columnas y filas por archivo
    print("1. COLUMNAS Y FILAS POR ARCHIVO")
    print(sep)
    print(f"  {'Archivo':<30} {'Columnas':>10} {'Registros':>12}")
    print(f"  {'─'*30} {'─'*10} {'─'*12}")
    for year in YEARS:
        fname = f"COVID19MEXICO {year}.csv"
        ncols = len(headers_by_year[year])
        nrows = rows_by_year[year]
        print(f"  {fname:<30} {ncols:>10,} {nrows:>12,}")

    # Columnas comunes
    print(f"\n2. COLUMNAS COMUNES A LOS 7 ARCHIVOS ({len(common_cols)} columnas)")
    print(sep)
    for i, col in enumerate(common_cols, 1):
        print(f"  {i:>3}. {col}")

    # Columnas parciales
    print(f"\n3. COLUMNAS QUE APARECEN SOLO EN ALGUNOS ARCHIVOS ({len(partial_cols)} columnas)")
    print(sep)
    for col, present in sorted(partial_cols.items()):
        present_str = ", ".join(str(y) for y in present)
        absent = [y for y in YEARS if y not in present]
        absent_str = ", ".join(str(y) for y in absent)
        print(f"  {col}")
        print(f"      Presente en : {present_str}")
        print(f"      Ausente en  : {absent_str}")

    # Posibles renombrados
    print(f"\n4. POSIBLES COLUMNAS RENOMBRADAS ({len(rename_candidates)} pares detectados)")
    print(sep)
    if rename_candidates:
        for item in rename_candidates:
            ya = ", ".join(str(y) for y in item["years_a"])
            yb = ", ".join(str(y) for y in item["years_b"])
            print(f"  «{item['col_a']}» (en {ya})")
            print(f"    → «{item['col_b']}» (en {yb})  [similitud: {item['similitud']}]")
    else:
        print("  No se detectaron pares con similitud suficiente.")

    print(f"\n{'═' * 70}")
    print(f"  Reporte exportado en: reporte_encabezados.csv")
    print(f"{'═' * 70}\n")


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    # 1. Leer encabezados y contar filas
    headers_by_year: dict[int, list[str]] = {}
    rows_by_year: dict[int, int] = {}

    for year, path in FILES.items():
        print(f"Leyendo {os.path.basename(path)} ...", end=" ", flush=True)
        headers_by_year[year] = read_headers(path)
        rows_by_year[year] = count_rows(path)
        print(f"{len(headers_by_year[year])} columnas, {rows_by_year[year]:,} registros")

    # 2. Conjunto total de columnas (orden: aparición por año)
    all_cols_ordered: list[str] = []
    seen: set[str] = set()
    for year in YEARS:
        for col in headers_by_year[year]:
            if col not in seen:
                all_cols_ordered.append(col)
                seen.add(col)

    # 3. Columnas comunes (presentes en los 7 archivos)
    sets = [set(headers_by_year[y]) for y in YEARS]
    common_cols = sorted(set.intersection(*sets))

    # 4. Columnas parciales
    partial_cols: dict[str, list[int]] = {}
    for col in all_cols_ordered:
        present_in = [y for y in YEARS if col in headers_by_year[y]]
        if len(present_in) < len(YEARS):
            partial_cols[col] = present_in

    # 5. Posibles renombrados
    rename_candidates = find_possible_renames(headers_by_year)

    # 6. Exportar matriz CSV
    write_matrix_report(all_cols_ordered, headers_by_year, OUTPUT_REPORT)

    # 7. Resumen en consola
    print_summary(headers_by_year, rows_by_year, common_cols, partial_cols, rename_candidates)


if __name__ == "__main__":
    main()
