"""
Normaliza los CSV de COVID-19 México 2020-2026 al esquema unificado de 43 columnas.

Contexto (ver reporte_analisis_encabezados.md y reporte_normalizar_archivos.md):
  Los archivos 2020-2023 tienen 40 columnas con nomenclatura legacy de la SSA.
  A partir de 2024 la SSA amplió la vigilancia a influenza, renombrando columnas
  y añadiendo 2 nuevas, resultando en un esquema de 42 columnas.

  DECISIÓN DE NORMALIZACIÓN (ver reporte_auditoria_catalogos.md):
  RESULTADO_LAB (2020-2023) y RESULTADO_PCR (2024-2026) comparten nombre de
  columna pero tienen catálogos de valores completamente distintos. Renombrar
  uno al otro mezcla catálogos sin posibilidad de recuperación en pasos
  posteriores. La solución es conservar AMBAS columnas en el esquema canónico,
  colocando "NA" donde el dato no aplica por año.

Transformaciones aplicadas a 2020-2023:
  CLASIFICACION_FINAL  → CLASIFICACION_FINAL_COVID   (renombrado; catálogos idénticos)
  + RESULTADO_PCR             = "NA"  (columna no existía en legacy)
  + RESULTADO_PCR_COINFECCION = "NA"  (columna no existía en legacy)
  + CLASIFICACION_FINAL_FLU   = "NA"  (columna no existía en legacy)
  RESULTADO_LAB: conservada sin cambios con sus valores originales

Transformaciones aplicadas a 2024-2026:
  + RESULTADO_LAB = "NA"  (columna legacy que no existe en estos archivos)

Los 7 archivos quedan con 43 columnas en orden canónico idéntico.
Salida en CSV_NORMALIZADOS/ — los archivos fuente no se tocan.
"""

import gc
import os
import time

import pandas as pd
import psutil

# ── Configuración ──────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.dirname(__file__))
CSV_DIR    = os.path.join(BASE_DIR, "CSV_ORIGINALES")
OUTPUT_DIR = os.path.join(BASE_DIR, "CSV_NORMALIZADOS")
YEARS      = [2020, 2021, 2022, 2023, 2024, 2025, 2026]
CHUNKSIZE  = 50_000

# Solo se renombra CLASIFICACION_FINAL (catálogos idénticos antes y después de 2024).
# RESULTADO_LAB NO se renombra: su catálogo es incompatible con RESULTADO_PCR.
COLUMN_MAP = {
    "CLASIFICACION_FINAL": "CLASIFICACION_FINAL_COVID",
}

# Esquema canónico de 43 columnas.
# RESULTADO_LAB (pos 33) y RESULTADO_PCR (pos 34) coexisten:
#   - 2020-2023: RESULTADO_LAB contiene datos; RESULTADO_PCR = "NA"
#   - 2024-2026: RESULTADO_LAB = "NA"; RESULTADO_PCR contiene datos
TARGET_COLUMNS = [
    # Identificación y unidad médica
    "FECHA_ACTUALIZACION", "ID_REGISTRO", "ORIGEN", "SECTOR", "ENTIDAD_UM",
    # Paciente
    "SEXO", "ENTIDAD_NAC", "ENTIDAD_RES", "MUNICIPIO_RES", "TIPO_PACIENTE",
    # Fechas
    "FECHA_INGRESO", "FECHA_SINTOMAS", "FECHA_DEF",
    # Condición clínica
    "INTUBADO", "NEUMONIA",
    # Demografía
    "EDAD", "NACIONALIDAD", "EMBARAZO", "HABLA_LENGUA_INDIG", "INDIGENA",
    # Comorbilidades
    "DIABETES", "EPOC", "ASMA", "INMUSUPR", "HIPERTENSION", "OTRA_COM",
    "CARDIOVASCULAR", "OBESIDAD", "RENAL_CRONICA", "TABAQUISMO", "OTRO_CASO",
    # Laboratorio PCR (pos 32-35)
    # pos 33: legacy 2020-2023 / "NA" para 2024-2026
    # pos 34: actual 2024-2026 / "NA" para 2020-2023
    "TOMA_MUESTRA_LAB", "RESULTADO_LAB", "RESULTADO_PCR", "RESULTADO_PCR_COINFECCION",
    # Laboratorio Antígeno (pos 36-37)
    "TOMA_MUESTRA_ANTIGENO", "RESULTADO_ANTIGENO",
    # Clasificación diagnóstica desagregada (pos 38-39)
    "CLASIFICACION_FINAL_COVID", "CLASIFICACION_FINAL_FLU",
    # Migración y procedencia
    "MIGRANTE", "PAIS_NACIONALIDAD", "PAIS_ORIGEN",
    # Hospitalización
    "UCI",
]


# ── Utilidades ─────────────────────────────────────────────────────────────────

def memory_mb() -> float:
    return psutil.Process(os.getpid()).memory_info().rss / 1024 / 1024


def progress_bar(current: int, total: int, width: int = 40) -> str:
    filled = int(width * current / total) if total else 0
    bar = "█" * filled + "░" * (width - filled)
    pct = 100 * current / total if total else 0
    return f"[{bar}] {pct:5.1f}%  ({current:,}/{total:,} filas)"


# ── Transformación de chunk ────────────────────────────────────────────────────

def normalize_chunk(chunk: pd.DataFrame, year: int) -> pd.DataFrame:
    """Transforma el chunk al esquema canónico de 43 columnas.

    Para 2020-2023:
      - Renombra CLASIFICACION_FINAL → CLASIFICACION_FINAL_COVID (catálogos idénticos).
      - Conserva RESULTADO_LAB con sus valores originales.
      - Añade RESULTADO_PCR, RESULTADO_PCR_COINFECCION, CLASIFICACION_FINAL_FLU = "NA".

    Para 2024-2026:
      - Añade RESULTADO_LAB = "NA" (columna legacy inexistente en estos archivos).
      - El resto ya tiene el esquema correcto.

    TARGET_COLUMNS reordena al esquema canónico en ambos casos.
    """
    if year <= 2023:
        chunk = chunk.rename(columns=COLUMN_MAP)
        chunk["RESULTADO_PCR"]            = "NA"
        chunk["RESULTADO_PCR_COINFECCION"] = "NA"
        chunk["CLASIFICACION_FINAL_FLU"]  = "NA"
    else:
        chunk["RESULTADO_LAB"] = "NA"

    return chunk[TARGET_COLUMNS]


# ── Procesamiento de un archivo ────────────────────────────────────────────────

def process_file(year: int) -> int:
    fname  = f"COVID19MEXICO {year}.csv"
    src    = os.path.join(CSV_DIR, fname)
    dst    = os.path.join(OUTPUT_DIR, fname)

    if not os.path.exists(src):
        print(f"  [AVISO] No encontrado: {src}")
        return 0

    # Estimar total de líneas para la barra de progreso (eficiente)
    with open(src, encoding="utf-8", errors="replace") as f:
        total_lines = sum(1 for _ in f) - 1  # excluye encabezado

    mem_before  = memory_mb()
    t0          = time.time()
    total_rows  = 0
    n_cols      = 0
    first_chunk = True

    reader = pd.read_csv(
        src,
        chunksize=CHUNKSIZE,
        dtype=str,        # preserva los datos exactos, evita conversiones implícitas
        keep_default_na=False,  # no convertir strings vacíos a NaN
    )

    for chunk in reader:
        chunk = normalize_chunk(chunk, year)

        if first_chunk:
            n_cols = len(chunk.columns)
            chunk.to_csv(dst, mode="w", header=True, index=False)
            first_chunk = False
        else:
            chunk.to_csv(dst, mode="a", header=False, index=False)

        total_rows += len(chunk)
        del chunk

        # Actualizar progreso en la misma línea
        print(f"\r  {progress_bar(total_rows, total_lines)}", end="", flush=True)

    print()  # salto de línea tras la barra

    # Liberar recursos del iterador antes de gc
    del reader
    gc.collect()

    elapsed    = time.time() - t0
    mem_after  = memory_mb()
    mem_delta  = mem_after - mem_before

    print(f"  Archivo   : {fname}")
    print(f"  Filas     : {total_rows:,}")
    print(f"  Columnas  : {n_cols}")
    print(f"  Tiempo    : {elapsed:.1f} s")
    print(f"  Memoria   : {mem_after:.0f} MB  (delta: {mem_delta:+.0f} MB)\n")

    return total_rows


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print(f"\n{'═' * 60}")
    print("  NORMALIZACIÓN CSV — COVID-19 MÉXICO 2020-2026")
    print(f"  Destino : {OUTPUT_DIR}")
    print(f"  Chunks  : {CHUNKSIZE:,} filas / chunk")
    print(f"{'═' * 60}\n")

    grand_total = 0

    for year in YEARS:
        print(f"── {year} {'─' * 50}")
        rows = process_file(year)
        grand_total += rows

    print(f"{'═' * 60}")
    print(f"  TOTAL FILAS PROCESADAS : {grand_total:,}")
    print(f"  Archivos guardados en  : CSV_NORMALIZADOS/")
    print(f"{'═' * 60}\n")


if __name__ == "__main__":
    main()
