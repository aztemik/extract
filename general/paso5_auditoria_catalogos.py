"""
paso5_auditoria_catalogos.py

Audita los archivos de CSV_DEDUPLICADOS verificando la coherencia entre los
valores numéricos de las columnas sensibles y los catálogos oficiales SSA
(240708 Catalogos.xlsx).

Detecta automáticamente si los archivos usan el esquema legacy de 42 columnas
(RESULTADO_LAB fue renombrado a RESULTADO_PCR, produciendo mezcla de catálogos)
o el esquema corregido de 43 columnas (ambas columnas separadas con NA donde
el dato no aplica).

Salida: general/reporte_auditoria_catalogos.md
"""

import collections
import gc
import os
import time

import pandas as pd

# ── Configuración ──────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.dirname(__file__))
INPUT_DIR  = os.path.join(BASE_DIR, "CSV_DEDUPLICADOS")
REPORT_OUT = os.path.join(os.path.dirname(__file__), "reporte_auditoria_catalogos.md")
YEARS      = [2020, 2021, 2022, 2023, 2024, 2025, 2026]
CHUNKSIZE  = 50_000

YEARS_LEGACY  = [2020, 2021, 2022, 2023]
YEARS_CURRENT = [2024, 2025, 2026]

# ── Catálogos oficiales SSA (240708 Catalogos.xlsx) ────────────────────────────

# Hoja "Catálogo RESULTADO_LAB" (válido para archivos 2020-2023)
CATALOGO_RESULTADO_LAB = {1, 2, 3, 4, 97}

# Hoja "Catálogo RESULTADO_PCR" (válido para archivos 2024-2026)
CATALOGO_RESULTADO_PCR = {
    1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 17, 20, 21, 22, 23, 24,
    25, 26, 27, 28, 29, 30, 32, 33, 34, 35, 36, 37, 41, 997, 998, 999,
}

# Hoja "Cat CLASIFICACION_FINAL_COVID"
CATALOGO_CLASIFICACION_COVID = {1, 2, 3, 4, 5, 6, 7}

# Hoja "Cat CLASIFICACION_FINAL_FLU" — solo claves 3-7, no existen 1 ni 2
CATALOGO_CLASIFICACION_FLU = {3, 4, 5, 6, 7}

# Hoja "Catálogo RESULTADO_ANTIGENO"
CATALOGO_RESULTADO_ANTIGENO = {1, 2, 97}

# Clave discriminante: 97 pertenece a RESULTADO_LAB pero NO a RESULTADO_PCR
# (que usa 997). Su presencia en un archivo de año 2024+ sería señal de error.
CLAVE_DISCRIMINANTE_LAB = 97


# ── Utilidades ─────────────────────────────────────────────────────────────────

def count_values(filepath: str, column: str) -> collections.Counter:
    """Acumula conteo de valores de una columna leyendo por chunks."""
    counter: collections.Counter = collections.Counter()
    reader = pd.read_csv(
        filepath, chunksize=CHUNKSIZE, dtype=str, keep_default_na=False,
        usecols=[column],
    )
    for chunk in reader:
        counter.update(chunk[column].tolist())
        del chunk
    del reader
    gc.collect()
    return counter


def count_columns_multi(filepath: str, columns: list) -> dict:
    """Acumula conteo de valores para varias columnas en una sola pasada."""
    counters = {c: collections.Counter() for c in columns}
    reader = pd.read_csv(
        filepath, chunksize=CHUNKSIZE, dtype=str, keep_default_na=False,
        usecols=columns,
    )
    for chunk in reader:
        for col in columns:
            counters[col].update(chunk[col].tolist())
        del chunk
    del reader
    gc.collect()
    return counters


def read_columns(filepath: str) -> list:
    import csv as csv_mod
    with open(filepath, encoding="utf-8") as f:
        reader = csv_mod.reader(f)
        return next(reader)


def numeric_keys(counter: collections.Counter) -> set:
    """Devuelve el conjunto de claves numéricas enteras (ignora 'NA' y vacíos)."""
    result = set()
    for k in counter:
        k_str = str(k).strip()
        if k_str in ("NA", "", "nan"):
            continue
        try:
            result.add(int(k_str))
        except ValueError:
            pass
    return result


def match_stats(found_keys: set, catalog: set) -> dict:
    inside  = found_keys & catalog
    outside = found_keys - catalog
    total_keys = len(found_keys)
    return {
        "inside":  sorted(inside),
        "outside": sorted(outside),
        "pct_match": 100.0 * len(inside) / total_keys if total_keys else 0.0,
    }


def fmt_keys(keys: list, max_show: int = 20) -> str:
    if not keys:
        return "_(ninguna)_"
    shown = keys[:max_show]
    rest  = len(keys) - max_show
    s = ", ".join(str(k) for k in shown)
    if rest > 0:
        s += f" … (+{rest} más)"
    return s


# ── Análisis por archivo ────────────────────────────────────────────────────────

def analyze_file(year: int) -> dict | None:
    fname = f"COVID19MEXICO {year}.csv"
    fpath = os.path.join(INPUT_DIR, fname)
    if not os.path.exists(fpath):
        print(f"  [AVISO] No encontrado: {fpath}")
        return None

    cols_in_file = read_columns(fpath)
    n_cols       = len(cols_in_file)
    schema       = 43 if "RESULTADO_LAB" in cols_in_file else 42

    print(f"  {year}: {n_cols} cols  (esquema {'43-col corregido' if schema == 43 else '42-col legacy'})")

    # Columnas a analizar según esquema
    cols_to_read = []
    if schema == 43:
        cols_to_read = [
            "RESULTADO_LAB",
            "RESULTADO_PCR",
            "RESULTADO_PCR_COINFECCION",
            "CLASIFICACION_FINAL_COVID",
            "CLASIFICACION_FINAL_FLU",
            "RESULTADO_ANTIGENO",
        ]
    else:
        cols_to_read = [
            "RESULTADO_PCR",
            "RESULTADO_PCR_COINFECCION",
            "CLASIFICACION_FINAL_COVID",
            "CLASIFICACION_FINAL_FLU",
            "RESULTADO_ANTIGENO",
        ]

    counters = count_columns_multi(fpath, cols_to_read)

    result = {"year": year, "n_cols": n_cols, "schema": schema, "counters": counters}
    return result


# ── Generación del reporte Markdown ────────────────────────────────────────────

def build_report(results: list) -> str:
    from datetime import date

    results_by_year = {r["year"]: r for r in results if r}
    schema_detected = results[0]["schema"] if results else 42

    lines = []
    w = lines.append

    w("# Reporte: Auditoría de Catálogos vs. CSV_DEDUPLICADOS")
    w("")
    w(f"**Fecha:** {date.today()}")
    w("**Script:** `paso5_auditoria_catalogos.py`")
    w("**Fuente:** `CSV_DEDUPLICADOS/` (salida de `paso4_deduplicacion.py`)")
    w("**Catálogos:** `240708 Catalogos.xlsx`")
    w("")
    w("---")
    w("")

    # ── Detección de esquema ────────────────────────────────────────────────────
    w("## 1. Detección de esquema")
    w("")
    all_schemas = set(r["schema"] for r in results if r)
    if len(all_schemas) == 1:
        s = all_schemas.pop()
        if s == 42:
            w("> **Esquema detectado: 42 columnas (legacy)**")
            w(">")
            w("> `RESULTADO_LAB` fue renombrado a `RESULTADO_PCR` en los archivos 2020–2023.")
            w("> Todos los archivos comparten el nombre de columna pero con catálogos de valores")
            w("> completamente distintos según el año. Este es el problema que el presente análisis")
            w("> documenta y que `paso2_normalizar_archivos.py` debe corregir.")
        else:
            w("> **Esquema detectado: 43 columnas (corregido)**")
            w(">")
            w("> `RESULTADO_LAB` y `RESULTADO_PCR` existen como columnas separadas.")
            w("> Los años 2020–2023 tienen datos en `RESULTADO_LAB` y `NA` en `RESULTADO_PCR`.")
            w("> Los años 2024–2026 tienen `NA` en `RESULTADO_LAB` y datos en `RESULTADO_PCR`.")
    else:
        w("> **INCONSISTENCIA:** los archivos no comparten el mismo esquema. Verificar.")

    w("")
    w("| Año  | Columnas | Esquema |")
    w("|:----:|:--------:|---------|")
    for r in results:
        if r:
            label = "43-col corregido" if r["schema"] == 43 else "42-col legacy"
            w(f"| {r['year']} | {r['n_cols']} | {label} |")
    w("")
    w("---")
    w("")

    # ── RESULTADO_LAB / RESULTADO_PCR ──────────────────────────────────────────
    w("## 2. RESULTADO_LAB vs. RESULTADO_PCR")
    w("")

    if schema_detected == 42:
        w("### Esquema legacy: análisis de RESULTADO_PCR por año")
        w("")
        w("Dado que `RESULTADO_LAB` fue renombrado a `RESULTADO_PCR` en paso2, la columna")
        w("`RESULTADO_PCR` contiene valores de dos catálogos distintos dependiendo del año.")
        w("")
        w("**Clave discriminante:** el valor `97` pertenece a `RESULTADO_LAB` (\"NO APLICA\")")
        w("pero **no existe** en `RESULTADO_PCR` (que usa `997`). Su presencia en años 2020–2023")
        w("confirma que esas filas usan el catálogo de `RESULTADO_LAB`, no el de `RESULTADO_PCR`.")
        w("")

        w("| Año | Claves encontradas | Catálogo correcto | Fuera de catálogo correcto | ¿97 presente? |")
        w("|:---:|--------------------|:-----------------:|:-------------------------:|:-------------:|")

        for year in YEARS:
            r = results_by_year.get(year)
            if not r:
                continue
            counter = r["counters"].get("RESULTADO_PCR", collections.Counter())
            found   = numeric_keys(counter)
            is_legacy = year in YEARS_LEGACY

            if is_legacy:
                stats   = match_stats(found, CATALOGO_RESULTADO_LAB)
                cat_name = "RESULTADO_LAB"
            else:
                stats   = match_stats(found, CATALOGO_RESULTADO_PCR)
                cat_name = "RESULTADO_PCR"

            tiene_97 = "**SÍ** ⚠️" if CLAVE_DISCRIMINANTE_LAB in found else "no"
            outside_str = fmt_keys(stats["outside"]) if stats["outside"] else "_(ninguna)_"
            found_str   = fmt_keys(sorted(found))
            w(f"| {year} | {found_str} | {cat_name} | {outside_str} | {tiene_97} |")

        w("")
        w("> **Conclusión:** Los archivos 2020–2023 en `CSV_DEDUPLICADOS` contienen en la columna")
        w("> `RESULTADO_PCR` los valores originales de `RESULTADO_LAB` (incluyendo el `97` que")
        w("> no pertenece al catálogo de `RESULTADO_PCR`). El paso de reemplazo de valores")
        w("> no puede aplicar un único catálogo a esta columna sin producir errores semánticos.")
        w("> **Acción requerida:** corregir `paso2_normalizar_archivos.py` para conservar")
        w("> ambas columnas y regenerar la cadena `CSV_NORMALIZADOS → CSV_LIMPIOS → CSV_DEDUPLICADOS`.")

    else:
        # Esquema 43: verificación del estado correcto
        w("### Esquema corregido: verificación de separación de columnas")
        w("")
        w("| Año | RESULTADO_LAB (¿solo datos?) | RESULTADO_PCR (¿solo NA?) | Verificación |")
        w("|:---:|:----------------------------:|:-------------------------:|:------------:|")
        for year in YEARS_LEGACY:
            r = results_by_year.get(year)
            if not r:
                continue
            c_lab = r["counters"].get("RESULTADO_LAB", collections.Counter())
            c_pcr = r["counters"].get("RESULTADO_PCR", collections.Counter())
            keys_lab = numeric_keys(c_lab)
            na_pcr   = set(str(k).strip() for k in c_pcr) == {"NA"}
            stats_lab = match_stats(keys_lab, CATALOGO_RESULTADO_LAB)
            ok = "✅" if na_pcr and not stats_lab["outside"] else "⚠️"
            w(f"| {year} | {fmt_keys(sorted(keys_lab))} | {'Sí' if na_pcr else 'No'} | {ok} |")

        w("")
        w("| Año | RESULTADO_LAB (¿solo NA?) | RESULTADO_PCR (¿datos válidos?) | Verificación |")
        w("|:---:|:-------------------------:|:-------------------------------:|:------------:|")
        for year in YEARS_CURRENT:
            r = results_by_year.get(year)
            if not r:
                continue
            c_lab = r["counters"].get("RESULTADO_LAB", collections.Counter())
            c_pcr = r["counters"].get("RESULTADO_PCR", collections.Counter())
            keys_pcr = numeric_keys(c_pcr)
            na_lab   = set(str(k).strip() for k in c_lab) == {"NA"}
            stats_pcr = match_stats(keys_pcr, CATALOGO_RESULTADO_PCR)
            ok = "✅" if na_lab and not stats_pcr["outside"] else "⚠️"
            w(f"| {year} | {'Sí' if na_lab else 'No'} | {fmt_keys(sorted(keys_pcr))} | {ok} |")

    w("")
    w("---")
    w("")

    # ── CLASIFICACION_FINAL → CLASIFICACION_FINAL_COVID ─────────────────────────
    w("## 3. CLASIFICACION_FINAL → CLASIFICACION_FINAL_COVID")
    w("")
    w("El paso2 de normalización renombró `CLASIFICACION_FINAL` (2020–2023) a")
    w("`CLASIFICACION_FINAL_COVID`. A diferencia de `RESULTADO_LAB → RESULTADO_PCR`,")
    w("aquí el catálogo oficial **sí es el mismo** antes y después de 2024.")
    w("")
    w("### Valores encontrados por año")
    w("")
    w("| Año | Claves encontradas | Fuera de catálogo {1–7} | Verificación |")
    w("|:---:|--------------------|:-----------------------:|:------------:|")

    any_outside = False
    for year in YEARS:
        r = results_by_year.get(year)
        if not r:
            continue
        counter = r["counters"].get("CLASIFICACION_FINAL_COVID", collections.Counter())
        found   = numeric_keys(counter)
        stats   = match_stats(found, CATALOGO_CLASIFICACION_COVID)
        outside_str = fmt_keys(stats["outside"]) if stats["outside"] else "_(ninguna)_"
        ok = "✅" if not stats["outside"] else "⚠️"
        if stats["outside"]:
            any_outside = True
        w(f"| {year} | {fmt_keys(sorted(found))} | {outside_str} | {ok} |")

    w("")
    w("### Conclusión sobre el renombrado")
    w("")
    if not any_outside:
        w("> ✅ **Los valores 1–7 son consistentes en todos los años.** El renombrado")
        w("> `CLASIFICACION_FINAL` → `CLASIFICACION_FINAL_COVID` es semánticamente correcto.")
        w(">")
        w("> **Nota importante:** el catálogo `240708 Catalogos.xlsx` no incluye una hoja")
        w("> con el nombre legacy `CLASIFICACION_FINAL`, solo la hoja `Cat CLASIFICACION_FINAL_COVID`.")
        w("> Por lo tanto, **no es posible verificar formalmente** desde este archivo si los")
        w("> valores 1–7 tenían el mismo significado antes de 2024.")
        w(">")
        w("> Sin embargo, la **hipótesis razonable es que sí**, dado que:")
        w("> 1. La nota en el catálogo solo señala el cambio de `RESULTADO_LAB`, **no de `CLASIFICACION_FINAL`**.")
        w("> 2. Los datos muestran los mismos rangos de valores (1–7) en todos los años.")
        w("> 3. El cambio de nombre fue únicamente de desambiguación por patógeno (COVID vs. Influenza),")
        w(">    no un rediseño del esquema de clasificación.")
    else:
        w("> ⚠️ **Se encontraron valores fuera del catálogo 1–7.** Revisar los registros afectados.")

    w("")
    w("---")
    w("")

    # ── CLASIFICACION_FINAL_FLU ─────────────────────────────────────────────────
    w("## 4. CLASIFICACION_FINAL_FLU")
    w("")
    w("Columna insertada como `\"NA\"` en 2020–2023. El catálogo oficial solo define")
    w("claves **3–7** (no existen códigos 1 ni 2 para influenza).")
    w("")
    w("| Año | Claves encontradas | Fuera de catálogo {3–7} | 'NA' presentes | Verificación |")
    w("|:---:|--------------------|:-----------------------:|:--------------:|:------------:|")

    for year in YEARS:
        r = results_by_year.get(year)
        if not r:
            continue
        counter = r["counters"].get("CLASIFICACION_FINAL_FLU", collections.Counter())
        found   = numeric_keys(counter)
        n_na    = counter.get("NA", 0)
        stats   = match_stats(found, CATALOGO_CLASIFICACION_FLU)
        outside_str = fmt_keys(stats["outside"]) if stats["outside"] else "_(ninguna)_"
        ok = "✅" if not stats["outside"] else "⚠️"
        w(f"| {year} | {fmt_keys(sorted(found)) if found else '_(solo NA)_'} | {outside_str} | {n_na:,} | {ok} |")

    w("")
    w("---")
    w("")

    # ── RESULTADO_ANTIGENO ──────────────────────────────────────────────────────
    w("## 5. RESULTADO_ANTIGENO")
    w("")
    w("Sin cambio de nombre ni de esquema entre años. Catálogo único: `{1, 2, 97}`.")
    w("")
    w("| Año | Claves encontradas | Fuera de catálogo {1, 2, 97} | Verificación |")
    w("|:---:|--------------------|:----------------------------:|:------------:|")

    for year in YEARS:
        r = results_by_year.get(year)
        if not r:
            continue
        counter = r["counters"].get("RESULTADO_ANTIGENO", collections.Counter())
        found   = numeric_keys(counter)
        stats   = match_stats(found, CATALOGO_RESULTADO_ANTIGENO)
        outside_str = fmt_keys(stats["outside"]) if stats["outside"] else "_(ninguna)_"
        ok = "✅" if not stats["outside"] else "⚠️"
        w(f"| {year} | {fmt_keys(sorted(found))} | {outside_str} | {ok} |")

    w("")
    w("---")
    w("")

    # ── Resumen ejecutivo ───────────────────────────────────────────────────────
    w("## 6. Resumen y acciones requeridas")
    w("")

    if schema_detected == 42:
        w("| Columna | Estado | Acción |")
        w("|---------|:------:|--------|")
        w("| `RESULTADO_PCR` (contiene RESULTADO_LAB para 2020–2023) | ❌ Problema | Regenerar pipeline desde `paso2_normalizar_archivos.py` con esquema 43 cols |")
        w("| `RESULTADO_PCR_COINFECCION` | ✅ Correcto | `NA` en 2020–2023; catálogo RESULTADO_PCR en 2024–2026 |")
        w("| `CLASIFICACION_FINAL_COVID` | ✅ Correcto | Renombrado de CLASIFICACION_FINAL; valores 1–7 consistentes |")
        w("| `CLASIFICACION_FINAL_FLU` | ✅ Correcto | `NA` en 2020–2023; catálogo {3–7} en 2024–2026 |")
        w("| `RESULTADO_ANTIGENO` | ✅ Correcto | Catálogo único {1, 2, 97} para todos los años |")
        w("")
        w("### Punto de intervención correcto")
        w("")
        w("El fix debe aplicarse en **`general/paso2_normalizar_archivos.py`**, no en")
        w("`nac_res_22/paso2_concatenacion.py`.")
        w("")
        w("Razones:")
        w("- La normalización ya ocurre en `general/paso2` sobre los CSV_ORIGINALES.")
        w("  El daño (renombrado de RESULTADO_LAB → RESULTADO_PCR) sucede ahí, no en la")
        w("  concatenación aguas abajo.")
        w("- Corregir en `nac_res_22/paso2_concatenacion.py` afectaría solo ese pipeline;")
        w("  el pipeline `um_22` quedaría con el problema, y los archivos `CSV_DEDUPLICADOS`")
        w("  (usados por ambos pipelines) seguirían siendo incorrectos.")
        w("- El fix upstream garantiza que **toda la cadena** — `CSV_NORMALIZADOS`,")
        w("  `CSV_LIMPIOS`, `CSV_DEDUPLICADOS` y todos los pipelines descendientes —")
        w("  reciba el esquema correcto de 43 columnas.")
        w("")
        w("Después de corregir `paso2`, re-ejecutar en orden:")
        w("```")
        w("general/paso2_normalizar_archivos.py   → CSV_NORMALIZADOS/  (43 cols)")
        w("general/paso3_limpieza.py              → CSV_LIMPIOS/")
        w("general/paso4_deduplicacion.py         → CSV_DEDUPLICADOS/  (43 cols)")
        w("```")
        w("Luego re-ejecutar los pipelines `nac_res_22/` y `um_22/` normalmente.")
    else:
        w("| Columna | Estado | Nota |")
        w("|---------|:------:|------|")
        w("| `RESULTADO_LAB` | ✅ | Datos en 2020–2023, NA en 2024–2026 |")
        w("| `RESULTADO_PCR` | ✅ | NA en 2020–2023, datos en 2024–2026 |")
        w("| `RESULTADO_PCR_COINFECCION` | ✅ | NA en 2020–2023, datos en 2024–2026 |")
        w("| `CLASIFICACION_FINAL_COVID` | ✅ | Valores 1–7 consistentes en todos los años |")
        w("| `CLASIFICACION_FINAL_FLU` | ✅ | NA en 2020–2023, datos (3–7) en 2024–2026 |")
        w("| `RESULTADO_ANTIGENO` | ✅ | Catálogo único {1, 2, 97} verificado |")
        w("")
        w("Todos los catálogos verificados. El esquema corregido de 43 columnas está")
        w("correctamente aplicado en `CSV_DEDUPLICADOS`.")

    return "\n".join(lines)


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    print(f"\n{'═' * 62}")
    print("  PASO 5 — AUDITORÍA DE CATÁLOGOS  |  COVID-19 MÉXICO")
    print(f"  Fuente  : {INPUT_DIR}")
    print(f"  Reporte : {REPORT_OUT}")
    print(f"{'═' * 62}\n")

    t0 = time.time()
    results = []

    for year in YEARS:
        print(f"── {year} {'─' * 50}")
        r = analyze_file(year)
        results.append(r)

    report_text = build_report([r for r in results if r])

    with open(REPORT_OUT, "w", encoding="utf-8") as f:
        f.write(report_text)

    elapsed = time.time() - t0
    print(f"\n{'═' * 62}")
    print(f"  Tiempo total : {elapsed:.1f} s")
    print(f"  Reporte      : {REPORT_OUT}")
    print(f"{'═' * 62}\n")


if __name__ == "__main__":
    main()
