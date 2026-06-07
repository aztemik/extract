"""
sequence/replacements.py — Reemplazos secuenciales de catálogo
COVID-19 México · Entidad 22 (Querétaro)

Uso:
  python3 sequence/replacements.py

Para agregar un nuevo paso: añadir una entrada a la lista STEPS siguiendo la
misma estructura. Al ejecutar, el script omitirá los pasos ya completados y
procesará solo los nuevos.

Para forzar la re-ejecución de un paso: eliminar su entrada de checkpoints.json
y borrar el archivo .csv correspondiente.

Tipos de paso:
  "column"  (str)  → un solo campo, mapping directo
  "columns" (list) → varios campos con el mismo mapping (paso multi-columna)
  type="compound"  → búsqueda compuesta (ENTIDAD_RES + MUNICIPIO_RES)
"""

import gc
import json
import os
import time
from datetime import date

import pandas as pd

# ── Rutas ─────────────────────────────────────────────────────────────────────

SEQUENCE_DIR    = os.path.dirname(os.path.abspath(__file__))
SOURCE_CSV      = os.path.join(os.path.dirname(SEQUENCE_DIR),
                               "FINAL_CSV", "COVID19MEXICO_entidad22_final.csv")
BASE_CSV        = os.path.join(SEQUENCE_DIR, "00_base.csv")
CHECKPOINT_FILE = os.path.join(SEQUENCE_DIR, "checkpoints.json")
REPORT_FILE     = os.path.join(SEQUENCE_DIR, "reporte.md")
CHUNKSIZE       = 50_000

# ── Catálogo compuesto MUNICIPIOS ─────────────────────────────────────────────
# Construye {f"{entidad_nombre}|{clave_municipio}": nombre_municipio}
# a partir de la hoja "Catálogo MUNICIPIOS" del Excel de catálogos SSA.
# Se ejecuta una sola vez al importar el módulo.

EXCEL_FILE = os.path.join(os.path.dirname(SEQUENCE_DIR), "240708 Catalogos.xlsx")

_ENTITY_CODE_TO_NAME = {
    "01": "AGUASCALIENTES",           "02": "BAJA CALIFORNIA",
    "03": "BAJA CALIFORNIA SUR",      "04": "CAMPECHE",
    "05": "COAHUILA DE ZARAGOZA",     "06": "COLIMA",
    "07": "CHIAPAS",                  "08": "CHIHUAHUA",
    "09": "CIUDAD DE MÉXICO",         "10": "DURANGO",
    "11": "GUANAJUATO",               "12": "GUERRERO",
    "13": "HIDALGO",                  "14": "JALISCO",
    "15": "MÉXICO",                   "16": "MICHOACÁN DE OCAMPO",
    "17": "MORELOS",                  "18": "NAYARIT",
    "19": "NUEVO LEÓN",               "20": "OAXACA",
    "21": "PUEBLA",                   "22": "QUERÉTARO",
    "23": "QUINTANA ROO",             "24": "SAN LUIS POTOSÍ",
    "25": "SINALOA",                  "26": "SONORA",
    "27": "TABASCO",                  "28": "TAMAULIPAS",
    "29": "TLAXCALA",                 "30": "VERACRUZ DE IGNACIO DE LA LLAVE",
    "31": "YUCATÁN",                  "32": "ZACATECAS",
    "36": "ESTADOS UNIDOS MEXICANOS", "97": "NO APLICA",
    "98": "SE IGNORA",                "99": "NO ESPECIFICADO",
}


def _build_municipio_flat_catalog() -> dict:
    """Lee el catálogo SSA y devuelve {entidad_nombre|clave_mun: nombre_mun}."""
    cat = pd.read_excel(EXCEL_FILE, sheet_name="Catálogo MUNICIPIOS", dtype=str)
    flat: dict[str, str] = {}
    for _, row in cat.iterrows():
        ent_code = str(row["CLAVE_ENTIDAD"]).strip().zfill(2)
        mun_code = str(row["CLAVE_MUNICIPIO"]).strip().zfill(3)
        mun_name = str(row["MUNICIPIO"]).strip()
        ent_name = _ENTITY_CODE_TO_NAME.get(ent_code)
        if ent_name:
            flat[f"{ent_name}|{mun_code}"] = mun_name
    return flat


MUNICIPIO_FLAT_CATALOG = _build_municipio_flat_catalog()

# ── Definición de pasos ───────────────────────────────────────────────────────
# Cada entrada define un reemplazo sobre una o varias columnas del CSV.
# "column"  (str)  → un solo campo
# "columns" (list) → varios campos con el mismo mapping (paso multi-columna)
# type="compound"  → compound_catalog + key_column (búsqueda por entidad+clave)

STEPS = [
    {
        "step":    1,
        "name":    "ORIGEN",
        "output":  "01_ORIGEN.csv",
        "column":  "ORIGEN",
        "mapping": {
            "1":  "USMER",
            "2":  "FUERA DE USMER",
            "99": "NO ESPECIFICADO",
        },
    },
    {
        "step":    2,
        "name":    "SECTOR",
        "output":  "02_SECTOR.csv",
        "column":  "SECTOR",
        "mapping": {
            "1":  "CRUZ ROJA",
            "2":  "DIF",
            "3":  "ESTATAL",
            "4":  "IMSS",
            "5":  "IMSS-BIENESTAR",
            "6":  "ISSSTE",
            "7":  "MUNICIPAL",
            "8":  "PEMEX",
            "9":  "PRIVADA",
            "10": "SEDENA",
            "11": "SEMAR",
            "12": "SSA",
            "13": "UNIVERSITARIO",
            "14": "CIJ",
            "15": "IMSS Bienestar OPD",
            "99": "NO ESPECIFICADO",
        },
    },
    {
        "step":    3,
        "name":    "SEXO",
        "output":  "03_SEXO.csv",
        "column":  "SEXO",
        "mapping": {
            "1":  "MUJER",
            "2":  "HOMBRE",
            "99": "NO ESPECIFICADO",
        },
    },
    {
        "step":    4,
        "name":    "TIPO_PACIENTE",
        "output":  "04_TIPO_PACIENTE.csv",
        "column":  "TIPO_PACIENTE",
        "mapping": {
            "1":  "AMBULATORIO",
            "2":  "HOSPITALIZADO",
            "99": "NO ESPECIFICADO",
        },
    },
    {
        "step":    5,
        "name":    "SI_NO",
        "output":  "05_SI_NO.csv",
        "columns": [
            "INTUBADO",
            "NEUMONIA",
            "EMBARAZO",
            "HABLA_LENGUA_INDIG",
            "INDIGENA",
            "DIABETES",
            "EPOC",
            "ASMA",
            "INMUSUPR",
            "HIPERTENSION",
            "OTRA_COM",
            "CARDIOVASCULAR",
            "OBESIDAD",
            "RENAL_CRONICA",
            "TABAQUISMO",
            "OTRO_CASO",
            "TOMA_MUESTRA_LAB",
            "TOMA_MUESTRA_ANTIGENO",
            "MIGRANTE",
            "UCI",
        ],
        "mapping": {
            "1":  "SI",
            "2":  "NO",
            "97": "NO APLICA",
            "98": "SE IGNORA",
            "99": "NO ESPECIFICADO",
        },
    },
    {
        "step":    6,
        "name":    "NACIONALIDAD",
        "output":  "06_NACIONALIDAD.csv",
        "column":  "NACIONALIDAD",
        "mapping": {
            "1":  "MEXICANA",
            "2":  "EXTRANJERA",
            "99": "NO ESPECIFICADO",
        },
    },
    {
        "step":    7,
        "name":    "RESULTADO_LAB",
        "output":  "07_RESULTADO_LAB.csv",
        "column":  "RESULTADO_LAB",
        "mapping": {
            "1":  "POSITIVO A SARS-COV-2",
            "2":  "NO POSITIVO A SARS-COV-2",
            "3":  "RESULTADO PENDIENTE",
            "4":  "RESULTADO NO ADECUADO",
            "97": "NO APLICA (CASO SIN MUESTRA)",
        },
    },
    {
        "step":    8,
        "name":    "RESULTADO_PCR",
        "output":  "08_RESULTADO_PCR.csv",
        "column":  "RESULTADO_PCR",
        "mapping": {
            "1":   "INFLUENZA AH1N1 PMD",
            "2":   "INFLUENZA A H1",
            "3":   "INFLUENZA A H3",
            "4":   "INFLUENZA B",
            "5":   "NEGATIVO",
            "6":   "MUESTRA NO ADECUADA",
            "7":   "ADENOVIRUS",
            "8":   "PARAINFLUENZA 1",
            "9":   "PARAINFLUENZA 2",
            "10":  "PARAINFLUENZA 3",
            "11":  "VIRUS SINCICIAL RESPIRATORIO",
            "13":  "INFLUENZA A NO SUBTIPIFICADA",
            "14":  "INFLUENZA A H5",
            "17":  "MUESTRA RECHAZADA",
            "20":  "VIRUS SINCICIAL RESPIRATORIO A",
            "21":  "VIRUS SINCICIAL RESPIRATORIO B",
            "22":  "CORONA 229E",
            "23":  "CORONA OC43",
            "24":  "CORONA SARS",
            "25":  "CORONA NL63",
            "26":  "CORONA HKU1",
            "27":  "MUESTRA QUE NO AMPLIFICO",
            "28":  "ENTEROV//RHINOVIRUS",
            "29":  "METAPNEUMOVIRUS",
            "30":  "MUESTRA SIN AISLAMIENTO",
            "32":  "PARAINFLUENZA 4",
            "33":  "MUESTRA SIN CELULAS",
            "34":  "SARS-CoV-2",
            "35":  "MERS-CoV",
            "36":  "SARS-CoV",
            "37":  "BOCAVIRUS",
            "41":  "MUESTRA NO RECIBIDA",
            "997": "NO APLICA (CASO SIN MUESTRA)",
            "998": "SIN COINFECCIÓN",
            "999": "PENDIENTE",
        },
    },
    {
        "step":    9,
        "name":    "RESULTADO_ANTIGENO",
        "output":  "09_RESULTADO_ANTIGENO.csv",
        "column":  "RESULTADO_ANTIGENO",
        "mapping": {
            "1":  "POSITIVO A SARS-COV-2",
            "2":  "NEGATIVO A SARS-COV-2",
            "97": "NO APLICA (CASO SIN MUESTRA)",
        },
    },
    {
        "step":    10,
        "name":    "CLASIFICACION_FINAL_COVID",
        "output":  "10_CLASIFICACION_FINAL_COVID.csv",
        "column":  "CLASIFICACION_FINAL_COVID",
        "mapping": {
            "1": "CASO DE COVID-19 CONFIRMADO POR ASOCIACIÓN CLÍNICA EPIDEMIOLÓGICA",
            "2": "CASO DE COVID-19 CONFIRMADO POR COMITÉ DE DICTAMINACIÓN",
            "3": "CASO DE SARS-COV-2 CONFIRMADO",
            "4": "INVÁLIDO POR LABORATORIO",
            "5": "NO REALIZADO POR LABORATORIO",
            "6": "CASO SOSPECHOSO",
            "7": "NEGATIVO A SARS-COV-2",
        },
    },
    {
        "step":    11,
        "name":    "CLASIFICACION_FINAL_FLU",
        "output":  "11_CLASIFICACION_FINAL_FLU.csv",
        "column":  "CLASIFICACION_FINAL_FLU",
        "mapping": {
            "3": "CASO DE INFLUENZA CONFIRMADO",
            "4": "INVÁLIDO POR LABORATORIO",
            "5": "NO REALIZADO POR LABORATORIO",
            "6": "CASO SOSPECHOSO",
            "7": "NEGATIVO A INFLUENZA",
        },
    },
    {
        "step":    12,
        "name":    "ENTIDADES",
        "output":  "12_ENTIDADES.csv",
        "columns": [
            "ENTIDAD_UM",
            "ENTIDAD_NAC",
            "ENTIDAD_RES",
        ],
        "mapping": {
            "01": "AGUASCALIENTES",
            "02": "BAJA CALIFORNIA",
            "03": "BAJA CALIFORNIA SUR",
            "04": "CAMPECHE",
            "05": "COAHUILA DE ZARAGOZA",
            "06": "COLIMA",
            "07": "CHIAPAS",
            "08": "CHIHUAHUA",
            "09": "CIUDAD DE MÉXICO",
            "10": "DURANGO",
            "11": "GUANAJUATO",
            "12": "GUERRERO",
            "13": "HIDALGO",
            "14": "JALISCO",
            "15": "MÉXICO",
            "16": "MICHOACÁN DE OCAMPO",
            "17": "MORELOS",
            "18": "NAYARIT",
            "19": "NUEVO LEÓN",
            "20": "OAXACA",
            "21": "PUEBLA",
            "22": "QUERÉTARO",
            "23": "QUINTANA ROO",
            "24": "SAN LUIS POTOSÍ",
            "25": "SINALOA",
            "26": "SONORA",
            "27": "TABASCO",
            "28": "TAMAULIPAS",
            "29": "TLAXCALA",
            "30": "VERACRUZ DE IGNACIO DE LA LLAVE",
            "31": "YUCATÁN",
            "32": "ZACATECAS",
            "36": "ESTADOS UNIDOS MEXICANOS",
            "97": "NO APLICA",
            "98": "SE IGNORA",
            "99": "NO ESPECIFICADO",
        },
    },
    {
        "step":    13,
        "name":    "MUNICIPIO_RES",
        "output":  "13_MUNICIPIO_RES.csv",
        "column":  "MUNICIPIO_RES",
        "condition": {"column": "ENTIDAD_RES", "equals": "QUERÉTARO"},
        "mapping": {
            "001": "AMEALCO DE BONFIL",
            "002": "PINAL DE AMOLES",
            "003": "ARROYO SECO",
            "004": "CADEREYTA DE MONTES",
            "005": "COLÓN",
            "006": "CORREGIDORA",
            "007": "EZEQUIEL MONTES",
            "008": "HUIMILPAN",
            "009": "JALPAN DE SERRA",
            "010": "LANDA DE MATAMOROS",
            "011": "EL MARQUÉS",
            "012": "PEDRO ESCOBEDO",
            "013": "PEÑAMILLER",
            "014": "QUERÉTARO",
            "015": "SAN JOAQUÍN",
            "016": "SAN JUAN DEL RÍO",
            "017": "TEQUISQUIAPAN",
            "018": "TOLIMÁN",
            "999": "NO ESPECIFICADO",
        },
    },
    {
        "step":            14,
        "name":            "MUNICIPIO_RES_COMPLETO",
        "type":            "compound",
        "output":          "14_MUNICIPIO_RES_COMPLETO.csv",
        "column":          "MUNICIPIO_RES",
        "key_column":      "ENTIDAD_RES",
        "compound_catalog": MUNICIPIO_FLAT_CATALOG,
    },
    # Agregar más pasos aquí siguiendo la misma estructura:
]

# ── Helpers de checkpoint ─────────────────────────────────────────────────────

def load_checkpoints() -> dict:
    if os.path.exists(CHECKPOINT_FILE):
        with open(CHECKPOINT_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {"base_done": False, "completed": []}


def save_checkpoints(cp: dict) -> None:
    with open(CHECKPOINT_FILE, "w", encoding="utf-8") as f:
        json.dump(cp, f, ensure_ascii=False, indent=2)


def completed_names(cp: dict) -> set:
    return {s["name"] for s in cp["completed"]}

# ── Copia base ────────────────────────────────────────────────────────────────

def ensure_base(cp: dict) -> None:
    if cp["base_done"]:
        print("  [SKIP] 00_base.csv — ya existe.\n")
        return

    print("  Copiando archivo fuente → 00_base.csv ...")
    t0 = time.time()
    write_header = True

    reader = pd.read_csv(SOURCE_CSV, chunksize=CHUNKSIZE, dtype=str,
                         keep_default_na=False)
    for chunk in reader:
        chunk.to_csv(BASE_CSV,
                     mode="w" if write_header else "a",
                     header=write_header, index=False)
        write_header = False
        del chunk

    gc.collect()
    elapsed = time.time() - t0
    rows = sum(1 for _ in open(BASE_CSV, encoding="utf-8")) - 1
    print(f"  {rows:,} filas copiadas en {elapsed:.1f} s\n")

    cp["base_done"] = True
    save_checkpoints(cp)

# ── Ejecución de un paso ──────────────────────────────────────────────────────

def run_step(step: dict, prev_file: str, cp: dict) -> None:
    name        = step["name"]
    out         = os.path.join(SEQUENCE_DIR, step["output"])
    is_compound = step.get("type") == "compound"
    is_multi    = "columns" in step and not is_compound
    cols        = step["columns"] if is_multi else [step["column"]]

    print(f"  Procesando paso {step['step']}: {name} ...")
    t0 = time.time()

    rows_total   = 0
    rows_replaced = 0
    write_header = True

    if is_compound:
        key_col      = step["key_column"]
        flat_catalog = step["compound_catalog"]
        entity_counts: dict[str, int] = {}
        unexpected_set: set[str]      = set()

        reader = pd.read_csv(prev_file, chunksize=CHUNKSIZE, dtype=str,
                             keep_default_na=False)
        for chunk in reader:
            rows_total += len(chunk)

            col = cols[0]
            compound_key = chunk[key_col] + "|" + chunk[col]
            replacement  = compound_key.map(flat_catalog)
            mask_replaced = replacement.notna()

            # Conteo de reemplazos por entidad
            for ent, cnt in chunk.loc[mask_replaced, key_col].value_counts().items():
                entity_counts[ent] = entity_counts.get(ent, 0) + int(cnt)

            # Detectar códigos numéricos sin mapeo en catálogo
            mask_numeric   = chunk[col].str.match(r"^\d+$")
            mask_unmatched = mask_numeric & ~mask_replaced
            if mask_unmatched.any():
                unmatched = (
                    chunk.loc[mask_unmatched, key_col] + "|" + chunk.loc[mask_unmatched, col]
                ).unique()
                unexpected_set.update(unmatched)

            chunk.loc[mask_replaced, col] = replacement[mask_replaced]
            rows_replaced += int(mask_replaced.sum())

            chunk.to_csv(out, mode="w" if write_header else "a",
                         header=write_header, index=False)
            write_header = False
            del chunk

        gc.collect()
        elapsed    = time.time() - t0
        unexpected = sorted(unexpected_set)

        result = {
            "step":              step["step"],
            "name":              name,
            "type":              "compound",
            "output":            step["output"],
            "date":              date.today().isoformat(),
            "duration_s":        round(elapsed, 1),
            "rows_total":        rows_total,
            "rows_replaced":     rows_replaced,
            "column":            col,
            "key_column":        key_col,
            "entity_counts":     entity_counts,
            "unexpected":        unexpected,
            "catalog_not_in_data": [],
        }

    else:
        mapping   = step["mapping"]
        condition = step.get("condition")

        col_value_counts: dict[str, dict[str, int]] = {c: {} for c in cols}
        rows_conditioned = 0

        reader = pd.read_csv(prev_file, chunksize=CHUNKSIZE, dtype=str,
                             keep_default_na=False)
        for chunk in reader:
            rows_total += len(chunk)

            if condition:
                cond_mask = chunk[condition["column"]] == condition["equals"]
                rows_conditioned += int(cond_mask.sum())

            for col in cols:
                if condition:
                    for val, cnt in chunk.loc[cond_mask, col].value_counts().items():
                        col_value_counts[col][val] = col_value_counts[col].get(val, 0) + int(cnt)
                    original = chunk[col].copy()
                    chunk.loc[cond_mask, col] = chunk.loc[cond_mask, col].map(
                        lambda x, m=mapping: m.get(x, x)
                    )
                else:
                    for val, cnt in chunk[col].value_counts().items():
                        col_value_counts[col][val] = col_value_counts[col].get(val, 0) + int(cnt)
                    original   = chunk[col].copy()
                    chunk[col] = chunk[col].map(lambda x, m=mapping: m.get(x, x))

                rows_replaced += int((original != chunk[col]).sum())

            chunk.to_csv(out, mode="w" if write_header else "a",
                         header=write_header, index=False)
            write_header = False
            del chunk

        gc.collect()
        elapsed = time.time() - t0

        all_vals_seen = set()
        for vc in col_value_counts.values():
            all_vals_seen.update(vc.keys())

        unexpected          = sorted(v for v in all_vals_seen if v not in mapping)
        catalog_not_in_data = sorted(
            k for k in mapping
            if not any(k in vc for vc in col_value_counts.values())
        )

        base_result = {
            "step":              step["step"],
            "name":              name,
            "output":            step["output"],
            "mapping":           mapping,
            "date":              date.today().isoformat(),
            "duration_s":        round(elapsed, 1),
            "rows_total":        rows_total,
            "rows_replaced":     rows_replaced,
            "unexpected":        unexpected,
            "catalog_not_in_data": catalog_not_in_data,
        }
        if condition:
            base_result["condition"]        = condition
            base_result["rows_conditioned"] = rows_conditioned

        if is_multi:
            result = {**base_result, "columns": cols, "col_value_counts": col_value_counts}
        else:
            result = {**base_result, "column": cols[0], "value_counts": col_value_counts[cols[0]]}

    cp["completed"].append(result)
    save_checkpoints(cp)
    write_report(cp)

    status = "✅ OK" if not unexpected else f"⚠️  {len(unexpected)} valores inesperados"
    print(f"  {status} — {rows_total:,} filas, {rows_replaced:,} reemplazos "
          f"en {elapsed:.1f} s → {step['output']}\n")

# ── Generación del reporte ────────────────────────────────────────────────────

def write_report(cp: dict) -> None:
    L = []

    # ── Encabezado ────────────────────────────────────────────────────────────
    L += [
        "# Reporte de Reemplazos — COVID-19 México Entidad 22",
        "",
        f"**Script:** `sequence/replacements.py` · "
        f"**Base:** `FINAL_CSV/COVID19MEXICO_entidad22_final.csv` · "
        f"**Actualizado:** {date.today().isoformat()}",
        "",
        "---",
        "",
        "## Funcionamiento",
        "",
        "El script aplica los reemplazos de forma **secuencial e incremental**: cada paso",
        "lee el CSV del paso anterior, transforma una columna y escribe un archivo nuevo.",
        "Los pasos completados quedan registrados en `checkpoints.json` y se omiten",
        "automáticamente en ejecuciones posteriores.",
        "",
        "| Acción | Cómo hacerlo |",
        "|--------|--------------|",
        "| Agregar un paso | Añadir entrada a `STEPS` en el script y ejecutar |",
        "| Re-ejecutar un paso | Eliminar su entrada de `checkpoints.json`, borrar el `.csv` y ejecutar |",
        "",
        "---",
        "",
    ]

    # ── Tabla resumen (índice de pasos) ───────────────────────────────────────
    if cp["completed"]:
        L += [
            "## Resumen",
            "",
            "| # | Columna / Grupo | Archivo de salida | Reemplazos | Inesperados | Fecha |",
            "|:-:|-----------------|-------------------|----------:|:-----------:|-------|",
        ]
        for r in cp["completed"]:
            status      = "✅" if not r["unexpected"] else f"⚠️ {len(r['unexpected'])}"
            is_multi    = "columns" in r
            is_compound = r.get("type") == "compound"
            if is_compound:
                col_label = f"`{r['column']}` (global)"
            elif is_multi:
                col_label = f"{r['name']} ({len(r['columns'])} cols)"
            else:
                col_label = f"`{r['column']}`"
            L.append(
                f"| {r['step']} | {col_label} | `{r['output']}` "
                f"| {r['rows_replaced']:,} | {status} | {r['date']} |"
            )
        L += ["", "---", ""]

    # ── Detalle por paso ──────────────────────────────────────────────────────
    for r in cp["completed"]:
        status_icon = "✅" if not r["unexpected"] else "⚠️"
        is_compound = r.get("type") == "compound"
        is_multi    = "columns" in r and not is_compound

        if is_compound:
            rows_skipped = r["rows_total"] - r["rows_replaced"]
            L += [
                f"## {status_icon} Paso {r['step']} — `{r['column']}` (reemplazo global por entidad) · {r['date']}",
                "",
                f"> Las {r['rows_replaced']:,} filas con código numérico (ENTIDAD_RES distinta de QUERÉTARO) "
                f"fueron reemplazadas usando la hoja *Catálogo MUNICIPIOS* del archivo "
                f"`240708 Catalogos.xlsx`. Las {rows_skipped:,} filas restantes "
                f"(ENTIDAD_RES == QUERÉTARO) ya tenían nombre de municipio desde el paso 13 y se conservaron sin cambio.",
                "",
                "| Entidad | Reemplazos |",
                "|---------|----------:|",
            ]
            for ent, cnt in sorted(r["entity_counts"].items(), key=lambda x: -x[1]):
                L.append(f"| {ent} | {cnt:,} |")
            if r["unexpected"]:
                L += [""]
                for val in r["unexpected"]:
                    L.append(f"| `{val}` | ⚠️ SIN MAPEO | — |")
            L.append("")

        elif is_multi:
            L += [
                f"## {status_icon} Paso {r['step']} — `{r['name']}` (catálogo general SI/NO) · {r['date']}",
                "",
                f"**Columnas procesadas ({len(r['columns'])}):** "
                + ", ".join(f"`{c}`" for c in r["columns"]),
                "",
            ]
            for col in r["columns"]:
                vc = r["col_value_counts"].get(col, {})
                L += [
                    f"### `{col}`",
                    "",
                    "| Clave | Descripción | Registros |",
                    "|:-----:|-------------|----------:|",
                ]
                for k, v in r["mapping"].items():
                    cnt = vc.get(k)
                    cnt_str = f"{cnt:,}" if cnt is not None else "—"
                    L.append(f"| `{k}` | {v} | {cnt_str} |")
                if r["unexpected"]:
                    for val in r["unexpected"]:
                        if val in vc:
                            L.append(f"| `{val}` | ⚠️ SIN MAPEO | {vc[val]:,} |")
                L.append("")
        else:
            cond = r.get("condition")
            header_suffix = ""
            if cond:
                header_suffix = f" (solo cuando `{cond['column']}` == `{cond['equals']}`)"
            L += [
                f"## {status_icon} Paso {r['step']} — `{r['column']}`{header_suffix} · {r['date']}",
                "",
            ]
            if cond:
                rows_cond  = r.get("rows_conditioned", 0)
                rows_skip  = r["rows_total"] - rows_cond
                L += [
                    f"> **Condición:** `{cond['column']}` == `{cond['equals']}` → "
                    f"{rows_cond:,} filas reemplazadas / "
                    f"{rows_skip:,} filas conservadas como código numérico "
                    f"(residen en otra entidad)",
                    "",
                ]
            L += [
                "| Clave | Descripción | Registros |",
                "|:-----:|-------------|----------:|",
            ]
            for k, v in r["mapping"].items():
                cnt = r["value_counts"].get(k)
                cnt_str = f"{cnt:,}" if cnt is not None else "—"
                L.append(f"| `{k}` | {v} | {cnt_str} |")
            if r["unexpected"]:
                for val in r["unexpected"]:
                    cnt = r["value_counts"].get(val, 0)
                    L.append(f"| `{val}` | ⚠️ SIN MAPEO | {cnt:,} |")
            L.append("")

        # Línea de métricas + observaciones
        notes = []
        if not r["unexpected"]:
            notes.append("✅ sin valores inesperados")
        else:
            vals = ", ".join(f"`{v}`" for v in r["unexpected"])
            notes.append(f"⚠️ valores sin mapeo conservados: {vals}")
        if r["catalog_not_in_data"]:
            keys = ", ".join(f"`{k}`" for k in r["catalog_not_in_data"])
            notes.append(f"ℹ️ claves sin datos: {keys}")

        label = "reemplazos totales" if is_multi else f"/ {r['rows_total']:,} filas reemplazadas"
        L.append(
            f"**{r['rows_replaced']:,} {label}** · "
            f"{r['duration_s']} s · `{r['output']}` · "
            + " · ".join(notes)
        )

        if r.get("notes"):
            L += ["", f"> **Conclusión:** {r['notes']}"]

        L += ["", "---", ""]

    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(L))

# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    cp   = load_checkpoints()
    done = completed_names(cp)

    print(f"\n{'═' * 60}")
    print("  REPLACEMENTS — Secuencia de reemplazos de catálogo")
    print(f"  Pasos completados previos: {len(cp['completed'])}")
    print(f"{'═' * 60}\n")

    ensure_base(cp)

    prev_file = BASE_CSV
    for step in STEPS:
        name = step["name"]
        if name in done:
            print(f"  [SKIP] Paso {step['step']}: {name} — ya completado.\n")
            prev_file = os.path.join(SEQUENCE_DIR, step["output"])
            continue
        run_step(step, prev_file, cp)
        prev_file = os.path.join(SEQUENCE_DIR, step["output"])

    print(f"{'═' * 60}")
    print(f"  Proceso completado. Pasos totales: {len(cp['completed'])}")
    print(f"  Reporte: {REPORT_FILE}")
    print(f"{'═' * 60}\n")


if __name__ == "__main__":
    main()
