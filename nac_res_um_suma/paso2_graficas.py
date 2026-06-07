"""
Paso 2 — Generación de gráficas del cruce `nac_res_um_suma`
Construye visualizaciones a partir de las cifras YA VERIFICADAS y publicadas
en `reporte_suma.md` (secciones 4-6): la suma de los dos pipelines de la
entidad 22 (NAC/RES==22 y UM==22), su comparación pre-dedup contra el
"maestro", y la convergencia exacta una vez aplicada la deduplicación
cross-año a ambos.

Cada serie de datos indica explícitamente de qué tabla del reporte proviene,
y se incluyen `assert` que comprueban que las sumas coinciden con los totales
documentados — no se reprocesan los CSV de origen (`suma_por_anio.py` ya
contiene las cifras consola-verificadas; aquí solo se grafican).

Salida: 3 archivos PNG guardados en esta misma carpeta (`nac_res_um_suma/`).
"""

import os

import matplotlib.pyplot as plt
import numpy as np

OUT_DIR = os.path.dirname(__file__)
YEARS = [2020, 2021, 2022, 2023, 2024, 2025, 2026]

COLOR_LEGACY = "#4C72B0"   # 2020-2023 (esquema 40 cols / vigilancia universal)
COLOR_ACTUAL = "#DD8452"   # 2024-2026 (esquema 42 cols / vigilancia centinela)


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 1 — Convergencia de los totales: pre-dedup → post-dedup → maestro
# Fuente: reporte_suma.md, tabla "Suma post-dedup (totales globales limpios)"
#         y fila "Total" de la tabla "Suma pre-dedup por año"
# ───────────────────────────────────────────────────────────────────────────

def grafica_convergencia_total():
    pre_dedup  = 449_988   # suma directa de archivos anuales filtrados (con dups cross-año)
    post_dedup = 443_837   # 438,357 (NAC/RES) + 5,480 (UM==22)
    maestro    = 443_837

    assert pre_dedup - post_dedup == 6_151, "Dups cross-año combinados deben ser 6,151"
    assert post_dedup == maestro, "El total post-dedup debe coincidir EXACTO con el maestro"

    etiquetas = [
        "Suma pre-dedup\n(444,278 + 5,710)",
        "Suma post-dedup\n(438,357 + 5,480)",
        "Maestro\n(referencia externa)",
    ]
    valores = [pre_dedup, post_dedup, maestro]
    colores = ["#C44E52", "#4C72B0", "#55A868"]

    fig, ax = plt.subplots(figsize=(9, 6.5))
    bars = ax.bar(etiquetas, valores, color=colores, width=0.55, edgecolor="white")
    ax.ticklabel_format(style="plain", axis="y")
    ax.set_ylim(438_500, 452_000)
    ax.set_ylabel("Registros (entidad 22 — Querétaro)")
    ax.set_title(
        "Convergencia de la suma NAC/RES==22 + UM==22 con el maestro\n"
        f"Pre-dedup: {pre_dedup:,} → Post-dedup: {post_dedup:,} = Maestro: {maestro:,} (diferencia: 0)\n"
        "(suma_por_anio.py · CSV_FILTRADOS_* + dedup finales de ambos pipelines)"
    )

    for bar, val in zip(bars, valores):
        ax.annotate(f"{val:,}", xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 5), textcoords="offset points", ha="center",
                    fontsize=11, fontweight="bold")

    ax.annotate(
        f"− {pre_dedup - post_dedup:,} duplicados\ncross-año combinados\n"
        "(5,921 de NAC/RES + 230 de UM==22)",
        xy=(0, pre_dedup), xytext=(0.55, 449_200),
        ha="center", fontsize=8.5, color="#C44E52",
        arrowprops=dict(arrowstyle="->", color="#C44E52"),
    )
    ax.text(
        1.5, 444_650, "Coincidencia EXACTA\n(diferencia = 0)",
        ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#55A868",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="#55A868"),
    )

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "grafica_convergencia_total_maestro.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 2 — Comparación anual: mi suma (pre-dedup) vs. maestro
# Fuente: reporte_suma.md, tabla "Suma pre-dedup por año"
# ───────────────────────────────────────────────────────────────────────────

def grafica_comparacion_anual_maestro():
    mi_suma = [77_379, 165_756, 141_697, 41_655, 10_300, 6_152, 7_049]
    maestro = [74_547, 167_344, 142_523, 42_004, 10_324, 6_231, 864]
    diferencias = [s - m for s, m in zip(mi_suma, maestro)]

    assert sum(mi_suma) == 449_988
    assert sum(maestro) == 443_837
    assert sum(diferencias) == 449_988 - 443_837 == 6_151
    assert diferencias == [2_832, -1_588, -826, -349, -24, -79, 6_185]

    x = np.arange(len(YEARS))
    width = 0.38

    fig, axes = plt.subplots(1, 2, figsize=(14, 6.5), gridspec_kw={"width_ratios": [1.4, 1]})

    ax1 = axes[0]
    b1 = ax1.bar(x - width / 2, mi_suma, width, label="Mi suma (NAC/RES + UM, pre-dedup)", color="#C44E52")
    b2 = ax1.bar(x + width / 2, maestro, width, label="Maestro (referencia externa)", color="#55A868")
    ax1.set_xticks(x)
    ax1.set_xticklabels(YEARS)
    ax1.set_xlabel("Año")
    ax1.set_ylabel("Registros")
    ax1.ticklabel_format(style="plain", axis="y")
    ax1.set_ylim(0, 185_000)
    ax1.set_title(
        "Suma por año: mi resultado (pre-dedup) vs. maestro\n"
        "Totales: 449,988 (mío) vs. 443,837 (maestro) · Σ diferencias = +6,151"
    )
    ax1.legend(loc="upper right", fontsize=8.5)
    for bars, dx in ((b1, -3), (b2, 3)):
        for bar in bars:
            h = bar.get_height()
            ax1.annotate(f"{h:,}", xy=(bar.get_x() + bar.get_width() / 2, h),
                         xytext=(dx, 3), textcoords="offset points",
                         ha="center", fontsize=7, rotation=35)

    ax2 = axes[1]
    colors = ["#C44E52" if d > 0 else "#4C72B0" for d in diferencias]
    bars = ax2.bar(YEARS, diferencias, color=colors, edgecolor="white")
    ax2.axhline(0, color="black", linewidth=0.8)
    ax2.set_xlabel("Año")
    ax2.set_ylabel("Diferencia (mi suma − maestro)")
    ax2.set_title(
        "Diferencia anual\n"
        "Σ = +6,151 = duplicados cross-año\nde ambos pipelines combinados"
    )
    for bar, val in zip(bars, diferencias):
        ax2.annotate(f"{val:+,}", xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                     xytext=(0, 4 if val >= 0 else -14), textcoords="offset points",
                     ha="center", fontsize=8, fontweight="bold")
    ax2.annotate(
        "2026 concentra casi\ntoda la diferencia\n(+6,185 ≈ +6,151 dups)",
        xy=(2026, 6_185), xytext=(2024.0, 4_700),
        fontsize=8, color="#C44E52", ha="center",
        arrowprops=dict(arrowstyle="->", color="#C44E52"),
    )

    fig.suptitle(
        "Las diferencias anuales se deben al criterio de agrupación: archivo de origen "
        "(pipeline) vs. FECHA_INGRESO (maestro) — el total post-dedup converge exacto",
        fontsize=9, y=0.015,
    )
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    out = os.path.join(OUT_DIR, "grafica_comparacion_anual_maestro.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 3 — Desglose de los duplicados cross-año combinados (6,151)
# Fuente: reporte_suma.md §5, tabla "Por año: diferencias metodológicas"
#         y §5 "Desglose de la diferencia en 2026"
# ───────────────────────────────────────────────────────────────────────────

def grafica_desglose_duplicados():
    componentes = ["Dups cross-año\nNAC/RES==22", "Dups cross-año\nUM==22", "Total combinado\n(= dif. pre-dedup)"]
    valores = [5_921, 230, 6_151]

    assert valores[0] + valores[1] == valores[2] == 6_151
    assert valores[2] == 449_988 - 443_837, "El total de dups debe igualar la diferencia pre-dedup vs. maestro"

    fig, ax = plt.subplots(figsize=(9, 6))
    colores = ["#4C72B0", "#DD8452", "#C44E52"]
    bars = ax.bar(componentes, valores, color=colores, width=0.5, edgecolor="white")
    ax.set_ylabel("Registros duplicados (re-publicados cross-año)")
    ax.set_title(
        "Duplicados cross-año detectados en cada pipeline — entidad 22\n"
        "5,921 (NAC/RES) + 230 (UM==22) = 6,151 ≡ diferencia pre-dedup vs. maestro (+6,151)\n"
        "Concentrados casi en su totalidad en el archivo 2026 (re-publicación de casos 2020-2025)"
    )

    for bar, val in zip(bars, valores):
        ax.annotate(f"{val:,}", xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 4), textcoords="offset points", ha="center",
                    fontsize=11, fontweight="bold")

    ax.annotate(
        "5,921 + 230 = 6,151\n(verificado contra Σ diferencias\nanuales pre-dedup vs. maestro)",
        xy=(2, 6_151), xytext=(1.15, 5_400),
        ha="center", fontsize=8.5, color="#C44E52",
        arrowprops=dict(arrowstyle="->", color="#C44E52"),
    )

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "grafica_desglose_duplicados_cross_anio.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


if __name__ == "__main__":
    grafica_convergencia_total()
    grafica_comparacion_anual_maestro()
    grafica_desglose_duplicados()
    print("\nGráficas generadas y verificadas contra las cifras de reporte_suma.md (§4-§6).")
