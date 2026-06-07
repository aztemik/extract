"""
Paso 2 — Generación de gráficas de la carpeta `producto1`
Construye visualizaciones a partir de las cifras YA VERIFICADAS y publicadas
en `reporte.md` (Cambios 2, 3 y 4): la cobertura de las 3 columnas derivadas
de fechas (`Días sin atención`, `Días contagio`, `Días atención`), los
totales de defunciones por año (2020-2026), y la tasa de mortalidad 2020
(general/hombres/mujeres) calculada cruzando el dataset con población INEGI
de Querétaro.

Cada serie de datos indica explícitamente de qué tabla del reporte proviene,
y se incluyen `assert` que comprueban que las sumas y tasas coinciden con los
totales documentados — no se reprocesan los CSV de 136-141 MB.

Salida: 3 archivos PNG guardados en esta misma carpeta (`producto1/`).
"""

import os

import matplotlib.pyplot as plt

OUT_DIR = os.path.dirname(__file__)

COLOR_LEGACY = "#4C72B0"   # azul   — años 2020-2023, esquema legacy / vigilancia universal
COLOR_ACTUAL = "#DD8452"   # naranja — años 2024-2026, esquema actual / vigilancia centinela
COLOR_OK     = "#55A868"   # verde
COLOR_NEUTRO = "#8C8C8C"   # gris   — valores nulos / sin calcular


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 1 — Defunciones registradas por año (2020-2026)
# Fuente: reporte.md, Cambio 3, tabla "Resultado"
# ───────────────────────────────────────────────────────────────────────────

def grafica_defunciones_por_anio():
    anios       = [2020, 2021, 2022, 2023, 2024, 2025, 2026]
    defunciones = [3_202, 4_518, 1_085, 406, 268, 221, 32]
    # azul = años legacy (esquema universal, 2020-2023) · naranja = años actuales (esquema centinela, 2024-2026)
    colores = [COLOR_LEGACY] * 4 + [COLOR_ACTUAL] * 3

    assert sum(defunciones) == 9_732, "El total de defunciones no coincide con el documentado"
    pico_2020_2021 = defunciones[0] + defunciones[1]
    assert round(pico_2020_2021 / 9_732 * 100, 0) == 79, \
        "2020+2021 deben concentrar ~79% del total (verificación de la observación del reporte)"

    fig, ax = plt.subplots(figsize=(9.5, 6))
    bars = ax.bar([str(a) for a in anios], defunciones, color=colores, edgecolor="white", width=0.6)
    ax.set_ylabel("Defunciones registradas (FECHA_DEF válida)")
    ax.set_title(
        "Defunciones por año — `producto1/14_MUNICIPIO_RES_COMPLETO_DIAS.csv`\n"
        "Total: 9,732 defunciones (2.19% del dataset, 443,837 filas)\n"
        "Azul = esquema legacy (2020-2023) · Naranja = esquema actual (2024-2026)"
    )

    for bar, val in zip(bars, defunciones):
        pct = val / 9_732 * 100
        ax.annotate(f"{val:,}\n({pct:.1f}%)", xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 4), textcoords="offset points", ha="center",
                    fontsize=8.5, fontweight="bold")

    ax.text(4, 3_900, "2020 + 2021 = 7,720\n(≈79% del total —\npicos de la pandemia)",
            ha="center", va="bottom", fontsize=9, fontweight="bold", color="#34495E",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#34495E"))

    ax.set_ylim(0, 5_300)
    fig.tight_layout()
    out = os.path.join(OUT_DIR, "grafica_defunciones_por_anio.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 2 — Cobertura de las 3 columnas derivadas de fechas
# Fuente: reporte.md, Cambio 2, tablas "Manejo de valores faltantes" y "Resultado esperado"
# ───────────────────────────────────────────────────────────────────────────

def grafica_cobertura_columnas_dias():
    columnas   = ["Días sin atención\n(INGRESO − SÍNTOMAS)", "Días contagio\n(DEF − SÍNTOMAS)",
                  "Días atención\n(DEF − INGRESO)"]
    calculado  = [443_837, 9_732, 9_732]
    nulo       = [0, 434_105, 434_105]

    for c, n in zip(calculado, nulo):
        assert c + n == 443_837, "Calculado + nulo debe ser igual al total de filas"
    assert calculado[0] == 443_837 and nulo[0] == 0, \
        "Días sin atención debe calcularse en el 100% de las filas (FECHA_INGRESO/SINTOMAS sin NA ni vacíos)"
    assert calculado[1] == calculado[2] == 9_732, \
        "Días contagio y Días atención dependen ambas de FECHA_DEF — misma cobertura"

    x = list(range(len(columnas)))
    width = 0.6

    fig, ax = plt.subplots(figsize=(9.5, 6))
    b_calc = ax.bar(x, calculado, width, label="Calculado (fechas válidas disponibles)",
                    color=COLOR_OK, edgecolor="white")
    b_null = ax.bar(x, nulo, width, bottom=calculado, label="`null` (sin FECHA_DEF válida)",
                    color=COLOR_NEUTRO, edgecolor="white")

    ax.set_xticks(x)
    ax.set_xticklabels(columnas, fontsize=9)
    ax.set_ylabel("Filas (de 443,837 totales)")
    ax.set_title(
        "Cobertura de las 3 columnas derivadas de fechas (Cambio 2)\n"
        "`Días sin atención`: 100% de cobertura · `Días contagio` / `Días atención`:\n"
        "dependen de FECHA_DEF — solo 9,732 filas (2.19%) tienen fecha válida"
    )

    # Etiqueta del segmento "calculado": con caja blanca para que se lea tanto sobre verde (barra 1)
    # como sobre gris (barras 2 y 3, donde el segmento verde es una franja delgada al pie)
    for bar, val in zip(b_calc, calculado):
        pct = val / 443_837 * 100
        ax.annotate(f"{val:,} ({pct:.2f}%)", xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 6), textcoords="offset points", ha="center",
                    fontsize=8, fontweight="bold", color=COLOR_OK,
                    bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor=COLOR_OK, linewidth=0.8))
    # Etiqueta del segmento "nulo" centrada en su propio segmento (solo donde mide más que una franja delgada)
    for bar, val, base in zip(b_null, nulo, calculado):
        if val == 0:
            continue
        y = base + val / 2
        pct = val / 443_837 * 100
        ax.annotate(f"{val:,}\n({pct:.2f}%)", xy=(bar.get_x() + bar.get_width() / 2, y),
                    ha="center", va="center", fontsize=8.5, fontweight="bold", color="white")

    ax.legend(fontsize=8.5, loc="lower center", bbox_to_anchor=(0.5, -0.32), ncol=2, frameon=False)
    ax.set_ylim(0, 480_000)
    fig.subplots_adjust(bottom=0.28)
    fig.tight_layout()
    out = os.path.join(OUT_DIR, "grafica_cobertura_columnas_dias.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 3 — Tasa de mortalidad 2020 (general / hombres / mujeres)
# Fuente: reporte.md, Cambio 4, tablas "Numerador" y "Resultado"
# ───────────────────────────────────────────────────────────────────────────

def grafica_tasa_mortalidad_2020():
    grupos      = ["General", "Hombres", "Mujeres"]
    defunciones = [2_725, 1_765, 960]
    poblacion   = [2_368_467, 1_156_820, 1_211_647]
    tasas_doc   = [1.1505, 1.5257, 0.7923]
    colores     = [COLOR_NEUTRO, COLOR_LEGACY, COLOR_ACTUAL]

    assert defunciones[1] + defunciones[2] == defunciones[0], \
        "Defunciones hombres + mujeres debe ser igual al total general"
    assert poblacion[1] + poblacion[2] == poblacion[0], \
        "Población hombres + mujeres debe ser igual al total general (INEGI 2020)"
    tasas_calc = [round(d / p * 1000, 4) for d, p in zip(defunciones, poblacion)]
    assert tasas_calc == tasas_doc, "La tasa recalculada no coincide con la documentada en el reporte"

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6), gridspec_kw={"width_ratios": [1, 1.1]})

    # --- Panel izquierdo: tasa de mortalidad (‰) ---
    bars = ax1.bar(grupos, tasas_doc, color=colores, edgecolor="white", width=0.55)
    ax1.set_ylabel("Tasa de mortalidad 2020 (defunciones por 1,000 habitantes)")
    ax1.set_title("Tasa bruta de mortalidad 2020\n(residentes de Querétaro, dataset COVID/respiratorio)")
    ax1.set_ylim(0, 1.9)
    for bar, val in zip(bars, tasas_doc):
        ax1.annotate(f"{val:.4f}‰", xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                     xytext=(0, 4), textcoords="offset points", ha="center",
                     fontsize=10, fontweight="bold")
    ax1.annotate("Hombres: ~1.93×\nla tasa de mujeres", xy=(1, 1.5257), xytext=(0.5, 1.72),
                 ha="center", fontsize=8.5, color="#34495E",
                 arrowprops=dict(arrowstyle="->", color="#34495E"))

    # --- Panel derecho: defunciones vs. población (escala log, contexto del cálculo) ---
    x = range(len(grupos))
    width = 0.35
    ax2.bar([i - width / 2 for i in x], defunciones, width, label="Defunciones 2020 (residentes Qro.)",
            color="#C44E52", edgecolor="white")
    ax2.bar([i + width / 2 for i in x], poblacion, width, label="Población Qro. 2020 (INEGI)",
            color="#64B5CD", edgecolor="white")
    ax2.set_yscale("log")
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(grupos)
    ax2.set_ylabel("Personas (escala logarítmica)")
    ax2.set_title("Numerador y denominador de la tasa\n(misma población: residentes de Querétaro)")
    for i, (d, p) in enumerate(zip(defunciones, poblacion)):
        ax2.annotate(f"{d:,}", xy=(i - width / 2, d), xytext=(0, 4), textcoords="offset points",
                     ha="center", fontsize=8, fontweight="bold")
        ax2.annotate(f"{p:,}", xy=(i + width / 2, p), xytext=(0, 4), textcoords="offset points",
                     ha="center", fontsize=8, fontweight="bold")
    # Leyenda debajo del panel — las barras de población (escala log) ocupan toda la zona superior,
    # cualquier posición "interior" (upper/center right, etc.) terminaba solapando alguna etiqueta numérica
    ax2.legend(fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False)

    fig.suptitle(
        "Tasa de mortalidad 2020 — `producto1/calcular_tasa_mortalidad.py` (Cambio 4)\n"
        "Tasa = (defunciones / población) × 1,000 · numerador y denominador filtrados por ENTIDAD_RES = QUERÉTARO",
        fontsize=11, fontweight="bold",
    )
    fig.tight_layout(rect=[0, 0.04, 1, 0.90])
    out = os.path.join(OUT_DIR, "grafica_tasa_mortalidad_2020.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


if __name__ == "__main__":
    grafica_defunciones_por_anio()
    grafica_cobertura_columnas_dias()
    grafica_tasa_mortalidad_2020()
    print("\nGráficas generadas y verificadas contra las cifras de reporte.md (Cambios 2, 3 y 4).")
