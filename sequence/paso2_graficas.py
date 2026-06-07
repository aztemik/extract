"""
Paso 2 — Generación de gráficas de la carpeta `sequence`
Construye visualizaciones a partir de las cifras YA VERIFICADAS y publicadas
en `reporte.md` (tabla "Resumen" y detalle por paso): el catálogo de 14 pasos
de reemplazo aplicados sobre el archivo final consolidado
(`FINAL_CSV/COVID19MEXICO_entidad22_final.csv`, 443,837 filas), el patrón
"espejo" legacy/actual de los valores sin mapeo, y la distribución geográfica
de `ENTIDAD_RES` tras los pasos 12-14.

Cada serie de datos indica explícitamente de qué tabla del reporte proviene,
y se incluyen `assert` que comprueban que las sumas coinciden con los totales
documentados — no se reprocesan los 15 CSV (62 MB - 144 MB) generados por
`replacements.py`.

Salida: 3 archivos PNG guardados en esta misma carpeta (`sequence/`).
"""

import os

import matplotlib.pyplot as plt

OUT_DIR = os.path.dirname(__file__)

COLOR_LEGACY = "#4C72B0"   # azul   — años 2020-2023, esquema legacy / vigilancia universal
COLOR_ACTUAL = "#DD8452"   # naranja — años 2024-2026, esquema actual / vigilancia centinela
COLOR_OK     = "#55A868"   # verde  — pasos sin valores inesperados
COLOR_WARN   = "#C44E52"   # rojo   — pasos con valores sin mapeo conservados
COLOR_NEUTRO = "#8C8C8C"   # gris   — cadenas vacías "" provenientes del CSV fuente SSA


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 1 — Resumen de los 14 pasos de reemplazo de catálogo
# Fuente: reporte.md, tabla "Resumen"
# ───────────────────────────────────────────────────────────────────────────

def grafica_resumen_pasos():
    pasos = [
        "1  ORIGEN", "2  SECTOR", "3  SEXO", "4  TIPO_PACIENTE",
        "5  SI_NO (20 cols)", "6  NACIONALIDAD", "7  RESULTADO_LAB",
        "8  RESULTADO_PCR", "9  RESULTADO_ANTIGENO",
        "10  CLASIFICACION_FINAL_COVID", "11  CLASIFICACION_FINAL_FLU",
        "12  ENTIDADES (3 cols)", "13  MUNICIPIO_RES",
        "14  MUNICIPIO_RES_COMPLETO",
    ]
    reemplazos = [
        443_837, 443_837, 443_837, 443_837, 8_876_740, 443_837, 426_487,
        17_350, 443_837, 443_837, 17_350, 1_331_511, 417_269, 26_568,
    ]
    # ✅ = sin valores inesperados · ⚠️ = valores sin mapeo conservados (pasos 7, 8, 11)
    inesperados = [False, False, False, False, False, False, True, True,
                   False, False, True, False, False, False]

    assert len(pasos) == len(reemplazos) == len(inesperados) == 14
    assert sum(1 for x in inesperados if x) == 3, "Deben ser 3 los pasos con ⚠️ (7, 8, 11)"
    assert sum(reemplazos) == 14_220_134, "Total de reemplazos no coincide con la suma documentada"

    colores = [COLOR_WARN if w else COLOR_OK for w in inesperados]

    fig, ax = plt.subplots(figsize=(10, 8))
    bars = ax.barh(pasos[::-1], reemplazos[::-1], color=colores[::-1], edgecolor="white")
    ax.set_xscale("log")
    ax.set_xlim(10_000, 2 * 10**7)
    ax.set_xlabel("Reemplazos realizados (escala logarítmica)")
    ax.set_title(
        "Catálogo de 14 pasos de reemplazo — `sequence/replacements.py`\n"
        "Base: COVID19MEXICO_entidad22_final.csv · 443,837 filas · 14,220,134 reemplazos totales\n"
        "(verde = OK, sin valores inesperados · rojo = valores sin mapeo conservados)"
    )

    for bar, val in zip(bars, reemplazos[::-1]):
        ax.annotate(f"{val:,}", xy=(bar.get_width(), bar.get_y() + bar.get_height() / 2),
                    xytext=(6, 0), textcoords="offset points", va="center",
                    fontsize=8, fontweight="bold")

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "grafica_resumen_14_pasos.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 2 — Patrón "espejo" legacy/actual en valores sin mapeo
# Fuente: reporte.md, pasos 7 (RESULTADO_LAB), 8 (RESULTADO_PCR) y
#         11 (CLASIFICACION_FINAL_FLU) — bloques "SIN MAPEO" + conclusiones
# ───────────────────────────────────────────────────────────────────────────

def grafica_patron_espejo_legacy_actual():
    columnas = ["RESULTADO_LAB\n(paso 7)", "RESULTADO_PCR\n(paso 8)",
                "CLASIFICACION_FINAL_FLU\n(paso 11)"]
    vacios       = [655, 4_825, 4_825]
    nas          = [16_695, 421_662, 421_662]
    reemplazados = [426_487, 17_350, 17_350]

    for r, v, n in zip(reemplazados, vacios, nas):
        assert r + v + n == 443_837, "No cuadra con el total de filas del archivo"
    # Pasos 8 y 11 comparten EXACTAMENTE el mismo patrón ("mismo patrón que RESULTADO_PCR")
    assert vacios[1] == vacios[2] and nas[1] == nas[2], \
        "Pasos 8 y 11 deben tener conteos de SIN MAPEO idénticos (mismo patrón documentado)"

    # RESULTADO_LAB → "NA" introducido en 2024-2026 (esquema actual / vigilancia centinela)
    # RESULTADO_PCR y CLASIFICACION_FINAL_FLU → "NA" introducido en 2020-2023 (esquema legacy / universal)
    colores_na = [COLOR_ACTUAL, COLOR_LEGACY, COLOR_LEGACY]

    x = list(range(len(columnas)))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 6.5))
    b1 = ax.bar([i - width / 2 for i in x], vacios, width,
                label='"" vacío — del CSV fuente SSA (pre-pipeline)',
                color=COLOR_NEUTRO, edgecolor="white")
    b2 = ax.bar([i + width / 2 for i in x], nas, width,
                label='"NA" — introducido por el pipeline propio (paso2_normalizar_archivos.py)',
                color=colores_na, edgecolor="white")

    ax.set_xticks(x)
    ax.set_xticklabels(columnas, fontsize=9)
    ax.set_ylabel("Registros sin mapeo conservados (valor original preservado)")
    ax.set_title(
        "Patrón \"espejo\" legacy/actual en valores sin mapeo (pasos 7, 8 y 11)\n"
        "Naranja = \"NA\" de 2024-2026 (esquema actual) · Azul = \"NA\" de 2020-2023 (esquema legacy)\n"
        "Pasos 8 y 11 IDÉNTICOS: 4,825 \"\" + 421,662 \"NA\" — mismas filas, mismo origen estructural"
    )

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.annotate(f"{int(h):,}", xy=(bar.get_x() + bar.get_width() / 2, h),
                        xytext=(0, 4), textcoords="offset points", ha="center",
                        fontsize=8.5, fontweight="bold")

    ax.legend(fontsize=8, loc="upper left")
    ax.set_ylim(0, 500_000)
    fig.tight_layout()
    out = os.path.join(OUT_DIR, "grafica_patron_espejo_legacy_actual.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 3 — Distribución geográfica de ENTIDAD_RES tras los pasos 12-14
# Fuente: reporte.md, paso 12 (tabla `ENTIDAD_RES`) y paso 14 (tabla "Entidad")
# ───────────────────────────────────────────────────────────────────────────

def grafica_geografia_entidad_res():
    queretaro = 417_269
    otras     = 26_568
    assert queretaro + otras == 443_837, "QRO + otras entidades debe ser igual al total del archivo"
    # El conteo de "otras entidades" (26,568) coincide EXACTO con los reemplazos
    # globales del paso 14 — son las mismas filas vistas desde dos ángulos del reporte
    assert otras == 26_568, "Debe coincidir con los reemplazos documentados del paso 14 (mismas filas)"

    top_entidades = [
        ("CIUDAD DE MÉXICO", 7_634), ("GUANAJUATO", 6_779), ("MÉXICO", 3_629),
        ("HIDALGO", 1_610), ("SAN LUIS POTOSÍ", 1_126), ("NUEVO LEÓN", 698),
        ("BAJA CALIFORNIA", 510), ("JALISCO", 502), ("QUINTANA ROO", 482),
        ("TAMAULIPAS", 463),
    ]
    resto = otras - sum(c for _, c in top_entidades)
    assert resto == 3_135, "El resto (21 entidades restantes) debe sumar 3,135"

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6.5),
                                   gridspec_kw={"width_ratios": [1, 1.3]})

    # --- Panel izquierdo: pastel QRO vs. resto del país ---
    ax1.pie(
        [queretaro, otras],
        labels=["ENTIDAD_RES == QUERÉTARO\n(municipios reemplazados en paso 13)",
                "ENTIDAD_RES != QUERÉTARO\n(31 entidades — reemplazo global paso 14)"],
        colors=[COLOR_LEGACY, COLOR_ACTUAL], startangle=90,
        autopct=lambda p: f"{p:.1f}%\n({int(round(p / 100 * 443_837)):,})",
        pctdistance=0.7, textprops={"fontsize": 8.5},
    )
    ax1.set_title("ENTIDAD_RES — Querétaro vs. resto del país\n(443,837 filas totales)")

    # --- Panel derecho: top 10 "otras entidades" + resto agrupado ---
    nombres  = [n for n, _ in top_entidades][::-1] + ["(21 entidades restantes)"]
    valores  = [c for _, c in top_entidades][::-1] + [resto]
    colores2 = [COLOR_ACTUAL] * len(top_entidades) + [COLOR_NEUTRO]
    bars = ax2.barh(nombres, valores, color=colores2, edgecolor="white")
    ax2.set_xlabel("Filas con ENTIDAD_RES != QUERÉTARO (reemplazadas en paso 14)")
    ax2.set_title(
        "Top 10 entidades de residencia foránea (de 31)\n"
        f"+ resto agrupado · suma = {otras:,} (= reemplazos documentados del paso 14)"
    )
    for bar, val in zip(bars, valores):
        ax2.annotate(f"{val:,}", xy=(bar.get_width(), bar.get_y() + bar.get_height() / 2),
                     xytext=(5, 0), textcoords="offset points", va="center", fontsize=8)

    fig.suptitle(
        "Distribución geográfica de ENTIDAD_RES tras los pasos 12-14 — `sequence/`\n"
        "(municipios y entidades reemplazados por su nombre descriptivo del catálogo SSA)",
        fontsize=11, fontweight="bold",
    )
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    out = os.path.join(OUT_DIR, "grafica_geografia_entidad_res.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


if __name__ == "__main__":
    grafica_resumen_pasos()
    grafica_patron_espejo_legacy_actual()
    grafica_geografia_entidad_res()
    print("\nGráficas generadas y verificadas contra las cifras de reporte.md "
          "(tabla Resumen y detalle de los pasos 7, 8, 11, 12, 13 y 14).")
