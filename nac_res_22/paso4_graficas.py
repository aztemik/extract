"""
Paso 4 — Generación de gráficas del pipeline `nac_res_22`
Construye visualizaciones a partir de las cifras YA VERIFICADAS y publicadas
en los reportes de los pasos 1 (filtrado) y 3 (deduplicación global). El
paso 2 (concatenación) no introduce cifras propias — su distribución por año
es la misma que "filas que pasaron el filtro" del paso1 (ya documentada con
un gráfico de barras ASCII en `reporte_concatenacion.md`) — por lo que se
representa junto con el paso1 en la gráfica 1, evitando duplicar información.

Cada serie de datos indica explícitamente de qué reporte y tabla proviene,
para poder verificarla por simple inspección. Se incluyen `assert` que
comprueban que las sumas coinciden con los totales documentados.

Salida: 3 archivos PNG guardados en esta misma carpeta (`nac_res_22/`).
"""

import os

import matplotlib.pyplot as plt

OUT_DIR = os.path.dirname(__file__)
YEARS = [2020, 2021, 2022, 2023, 2024, 2025, 2026]

COLOR_LEGACY = "#4C72B0"   # 2020-2023 (esquema 40 cols / vigilancia universal)
COLOR_ACTUAL = "#DD8452"   # 2024-2026 (esquema 42 cols / vigilancia centinela)
COLORS_SCHEMA = [COLOR_LEGACY] * 4 + [COLOR_ACTUAL] * 3


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 1 — Registros filtrados por año y % sobre el total nacional anual
# Fuente: reporte_filtrado.md, tabla "Resultado por archivo"
#         (= distribución por año de reporte_concatenacion.md, mismas cifras)
# ───────────────────────────────────────────────────────────────────────────

def grafica_filtrado_por_anio():
    pasaron = [76_126, 164_024, 140_456, 41_056, 9_888, 5_922, 6_806]
    pct_anual = [1.97, 1.86, 2.18, 3.36, 5.57, 3.77, 3.13]

    assert sum(pasaron) == 444_278, "No coincide con el total reportado en paso1/paso2"

    fig, ax1 = plt.subplots(figsize=(10, 6))

    bars = ax1.bar(YEARS, pasaron, color=COLORS_SCHEMA, edgecolor="white")
    ax1.set_xlabel("Año")
    ax1.set_ylabel("Registros filtrados (vínculo con entidad 22)")
    ax1.ticklabel_format(style="plain", axis="y")
    ax1.set_title(
        "Filtrado por entidad 22 (Querétaro) — registros por año\n"
        "ENTIDAD_NAC == 22 OR ENTIDAD_RES == 22 · Total: 444,278 de 20,924,988 (2.12%)"
    )

    for bar, val in zip(bars, pasaron):
        ax1.annotate(f"{val:,}", xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                     xytext=(0, 4), textcoords="offset points", ha="center", fontsize=8)

    ax2 = ax1.twinx()
    ax2.plot(YEARS, pct_anual, color="black", marker="o", linewidth=1.5, linestyle="--")
    ax2.set_ylabel("% del total nacional de ese año")
    ax2.set_ylim(0, 7)
    for x, p in zip(YEARS, pct_anual):
        ax2.annotate(f"{p:.2f}%", xy=(x, p), xytext=(0, 8), textcoords="offset points",
                     ha="center", fontsize=8, fontweight="bold")

    handles = [
        plt.Rectangle((0, 0), 1, 1, color=COLOR_LEGACY),
        plt.Rectangle((0, 0), 1, 1, color=COLOR_ACTUAL),
        plt.Line2D([0], [0], color="black", marker="o", linestyle="--"),
    ]
    labels = [
        "2020-2023 (vigilancia universal, ~20 M registros/año a nivel nacional)",
        "2024-2026 (vigilancia centinela, ~550 K registros/año a nivel nacional)",
        "% del total nacional de ese año (eje derecho)",
    ]
    ax1.legend(handles, labels, loc="upper right", fontsize=7.5)

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "grafica_paso1_filtrado_por_anio.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 2 — Composición del vínculo con la entidad 22
# Fuente: reporte_filtrado.md, tabla "Interpretación de los contadores"
# ───────────────────────────────────────────────────────────────────────────

def grafica_composicion_vinculo():
    categorias = [
        "Solo nació en Qro.\n(NAC, no RES)",
        "Solo reside en Qro.\n(RES, no NAC)",
        "Nació y reside\nen Qro. (ambas)",
    ]
    valores = [21_261, 149_198, 273_819]
    porcentajes = [4.79, 33.58, 61.63]
    colores = ["#8172B3", "#55A868", "#4C72B0"]

    assert sum(valores) == 444_278, "No coincide con el total filtrado en paso1"

    fig, ax = plt.subplots(figsize=(9, 6))
    wedges, _, autotexts = ax.pie(
        valores, labels=categorias, colors=colores, startangle=90,
        autopct=lambda p: f"{p:.2f}%\n({int(round(p / 100 * 444_278)):,})",
        pctdistance=0.7, textprops={"fontsize": 9},
    )
    for at in autotexts:
        at.set_fontsize(8.5)
        at.set_color("white")
        at.set_fontweight("bold")

    ax.set_title(
        "Composición del vínculo con la entidad 22 (Querétaro)\n"
        "444,278 registros filtrados — paso1_filtrado.py · reporte_filtrado.md"
    )

    # Verificación visual de que los % coinciden con el reporte
    assert porcentajes == [round(v / 444_278 * 100, 2) for v in valores]

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "grafica_paso1_composicion_vinculo.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 3 — Deduplicación global cross-año: concatenado → final
# Fuente: reporte_deduplicacion.md, tabla "Resultado"
# ───────────────────────────────────────────────────────────────────────────

def grafica_deduplicacion_global():
    etapas = ["Concatenado\n(7 archivos filtrados)", "Final deduplicado\n(− cross-año)"]
    valores = [444_278, 438_357]
    eliminados = 444_278 - 438_357

    assert eliminados == 5_921, "No coincide con los duplicados reportados en paso3"

    fig, ax = plt.subplots(figsize=(8.5, 6))
    bars = ax.bar(etapas, valores, color=["#4C72B0", "#55A868"], width=0.5, edgecolor="white")
    ax.ticklabel_format(style="plain", axis="y")
    ax.set_ylabel("Registros")
    ax.set_ylim(430_000, 446_000)
    ax.set_title(
        "Deduplicación global cross-año — COVID19MEXICO_nac_res_22\n"
        f"−{eliminados:,} registros (−1.333%) — mismo ID_REGISTRO repetido entre años distintos\n"
        "(paso3_deduplicacion.py · concat.csv → dedup.csv)"
    )

    for bar, val in zip(bars, valores):
        ax.annotate(f"{val:,}", xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 4), textcoords="offset points", ha="center", fontsize=10, fontweight="bold")

    # Flecha indicando la reducción
    ax.annotate(
        f"− {eliminados:,} duplicados\ncross-año (−1.333%)",
        xy=(1, valores[1]), xytext=(0.5, 442_500),
        ha="center", fontsize=9, color="#C44E52",
        arrowprops=dict(arrowstyle="->", color="#C44E52"),
    )

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "grafica_paso3_deduplicacion_global.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


if __name__ == "__main__":
    grafica_filtrado_por_anio()
    grafica_composicion_vinculo()
    grafica_deduplicacion_global()
    print("\nGráficas generadas y verificadas contra las cifras de los reportes paso1 y paso3.")
