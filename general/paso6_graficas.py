"""
Paso 6 — Generación de gráficas del pipeline `general`
Construye visualizaciones a partir de las cifras YA VERIFICADAS y publicadas
en los reportes de los pasos 1, 3 y 4 (tablas de resultados de ejecución).

No se reprocesan los CSV de origen (20,924,988 filas): los pasos 1-5 ya
midieron y documentaron estas cifras en sus respectivos reportes .md, y
volver a calcularlas implicaría repetir ejecuciones de varios minutos cada
una. Cada serie de datos de este script indica explícitamente de qué
reporte y tabla proviene, para poder verificarla por simple inspección.

Salida: 3 archivos PNG guardados en esta misma carpeta (`general/`).
"""

import os

import matplotlib.pyplot as plt

OUT_DIR = os.path.dirname(__file__)
YEARS = [2020, 2021, 2022, 2023, 2024, 2025, 2026]

# Paleta: legacy (40 cols, 2020-2023) vs esquema ampliado (42 cols, 2024-2026)
COLOR_LEGACY = "#4C72B0"
COLOR_ACTUAL = "#DD8452"
COLORS_SCHEMA = [COLOR_LEGACY] * 4 + [COLOR_ACTUAL] * 3


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 1 — Registros y columnas por año
# Fuente: reporte_analisis_encabezados.md, tabla "1. Columnas y filas por archivo"
# ───────────────────────────────────────────────────────────────────────────

def grafica_encabezados():
    registros = [3_868_396, 8_830_345, 6_451_944, 1_222_219, 177_618, 157_142, 217_324]
    columnas  = [40, 40, 40, 40, 42, 42, 42]

    assert sum(registros) == 20_924_988, "No coincide con el total reportado en paso1"

    fig, ax1 = plt.subplots(figsize=(10, 6))

    bars = ax1.bar(YEARS, registros, color=COLORS_SCHEMA, edgecolor="white")
    ax1.set_xlabel("Año")
    ax1.set_ylabel("Registros")
    ax1.set_title(
        "Registros y columnas por archivo de origen — COVID-19 México (2020-2026)\n"
        "Total: 20,924,988 registros · 38 columnas comunes + 6 con cambio de esquema en 2024"
    )
    ax1.ticklabel_format(style="plain", axis="y")

    for bar, val in zip(bars, registros):
        ax1.annotate(
            f"{val:,}",
            xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 4), textcoords="offset points",
            ha="center", va="bottom", fontsize=8,
        )

    ax2 = ax1.twinx()
    ax2.plot(YEARS, columnas, color="black", marker="o", linewidth=1.5, linestyle="--")
    ax2.set_ylabel("Columnas en el archivo de origen")
    ax2.set_ylim(35, 45)
    for x, c in zip(YEARS, columnas):
        ax2.annotate(f"{c}", xy=(x, c), xytext=(0, 8), textcoords="offset points",
                     ha="center", fontsize=9, fontweight="bold")

    handles = [
        plt.Rectangle((0, 0), 1, 1, color=COLOR_LEGACY),
        plt.Rectangle((0, 0), 1, 1, color=COLOR_ACTUAL),
        plt.Line2D([0], [0], color="black", marker="o", linestyle="--"),
    ]
    labels = [
        "Esquema legacy (40 cols): RESULTADO_LAB / CLASIFICACION_FINAL",
        "Esquema ampliado (42 cols): + RESULTADO_PCR / CLASIFICACION_FINAL_COVID-FLU",
        "Columnas por archivo (eje derecho)",
    ]
    ax1.legend(handles, labels, loc="upper right", fontsize=8)

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "grafica_paso1_encabezados.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 2 — Limpieza de FECHA_DEF: % reemplazado por año
# Fuente: reporte_limpieza.md, tabla "Resultado de ejecución"
# ───────────────────────────────────────────────────────────────────────────

def grafica_limpieza():
    porcentajes = [94.54, 97.94, 99.35, 99.17, 96.53, 96.44, 96.30]
    reemplazos  = [3_657_126, 8_648_559, 6_409_913, 1_212_116, 171_447, 151_543, 209_280]
    total_pct   = 97.78

    assert sum(reemplazos) == 20_459_984, "No coincide con el total reportado en paso3"

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(YEARS, porcentajes, color=COLORS_SCHEMA, edgecolor="white")
    ax.axhline(total_pct, color="black", linestyle="--", linewidth=1,
               label=f"Promedio global: {total_pct}%  (20,459,984 / 20,924,988 filas)")

    ax.set_ylim(90, 101)
    ax.set_xlabel("Año")
    ax.set_ylabel("% de filas con FECHA_DEF → \"NA\"")
    ax.set_title(
        "Limpieza de FECHA_DEF — sustitución del centinela \"9999-99-99\" por \"NA\"\n"
        "(paso3_limpieza.py · CSV_NORMALIZADOS → CSV_LIMPIOS)"
    )

    for bar, pct, n in zip(bars, porcentajes, reemplazos):
        ax.annotate(
            f"{pct:.2f}%\n({n:,})",
            xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 4), textcoords="offset points",
            ha="center", va="bottom", fontsize=7.5,
        )

    ax.legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    out = os.path.join(OUT_DIR, "grafica_paso3_limpieza_fecha_def.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 3 — Deduplicación: filas procesadas vs. duplicados eliminados
# Fuente: reporte_deduplicacion.md, tabla "Resultado por archivo"
# ───────────────────────────────────────────────────────────────────────────

def grafica_deduplicacion():
    filas_originales = [3_868_396, 8_830_345, 6_451_944, 1_222_219, 177_618, 157_142, 217_324]
    duplicados       = [0, 0, 0, 0, 0, 0, 0]

    assert sum(filas_originales) == 20_924_988, "No coincide con el total reportado en paso4"
    assert sum(duplicados) == 0, "El reporte documenta 0 duplicados eliminados"

    fig, ax = plt.subplots(figsize=(10, 6))

    x = range(len(YEARS))
    width = 0.4

    bars_orig = ax.bar([i - width / 2 for i in x], filas_originales, width,
                       label="Filas procesadas (= filas finales)", color="#55A868")
    bars_dup = ax.bar([i + width / 2 for i in x], [d if d else 0.01 for d in duplicados], width,
                      label="Duplicados eliminados (ID_REGISTRO repetido)", color="#C44E52")

    ax.set_xticks(list(x))
    ax.set_xticklabels(YEARS)
    ax.set_xlabel("Año")
    ax.set_ylabel("Registros")
    ax.ticklabel_format(style="plain", axis="y")
    ax.set_title(
        "Deduplicación por ID_REGISTRO — verificación de integridad\n"
        "(paso4_deduplicacion.py · CSV_LIMPIOS → CSV_DEDUPLICADOS)\n"
        "Resultado: 0 duplicados en 20,924,988 registros — los archivos anuales de la SSA son snapshots finales"
    )

    for bar, val in zip(bars_orig, filas_originales):
        ax.annotate(f"{val:,}", xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 4), textcoords="offset points", ha="center", fontsize=7.5)
    for bar in bars_dup:
        ax.annotate("0", xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 4), textcoords="offset points", ha="center", fontsize=8, color="#C44E52")

    ax.legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    out = os.path.join(OUT_DIR, "grafica_paso4_deduplicacion.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


if __name__ == "__main__":
    grafica_encabezados()
    grafica_limpieza()
    grafica_deduplicacion()
    print("\nGráficas generadas y verificadas contra las cifras de los reportes paso1, paso3 y paso4.")
