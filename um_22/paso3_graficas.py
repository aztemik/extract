"""
Paso 3 — Generación de gráficas del pipeline `um_22`
Construye visualizaciones a partir de las cifras YA VERIFICADAS y publicadas
en `reporte_um22.md` (secciones 2-4): el filtrado de pacientes foráneos
atendidos en unidades médicas de Querétaro, su deduplicación cross-año, y la
comparación de ambos pipelines (NAC/RES y UM==22) contra los resultados de
referencia del "maestro".

Cada serie de datos indica explícitamente de qué tabla del reporte proviene,
y se incluyen `assert` que comprueban que las sumas coinciden con los totales
documentados — no se reprocesan los CSV de origen.

Salida: 3 archivos PNG guardados en esta misma carpeta (`um_22/`).
"""

import os

import matplotlib.pyplot as plt
import numpy as np

OUT_DIR = os.path.dirname(__file__)
YEARS = [2020, 2021, 2022, 2023, 2024, 2025, 2026]


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 1 — Filtro UM==22: pacientes foráneos atendidos en Qro. por año
# Fuente: reporte_um22.md, tabla "Resultados finales (pacientes foráneos en UM de Querétaro)"
# (idéntica a la columna "Filtrados" de la tabla de verificación de integridad §4)
# ───────────────────────────────────────────────────────────────────────────

def grafica_filtro_um22():
    valores = [1_253, 1_732, 1_241, 599, 412, 230, 243]

    assert sum(valores) == 5_710, "No coincide con el total reportado en §4 (pre-dedup)"

    fig, ax = plt.subplots(figsize=(9, 6))
    bars = ax.bar(YEARS, valores, color="#4C72B0", edgecolor="white")
    ax.set_xlabel("Año")
    ax.set_ylabel("Registros (pre-deduplicación)")
    ax.set_title(
        "Filtro UM==22 AND NAC!=22 AND RES!=22 — pacientes foráneos\n"
        "atendidos en unidades médicas de Querétaro · Total: 5,710 registros (pre-dedup)\n"
        "(filtrar_um22.py · CSV_DEDUPLICADOS → CSV_FILTRADOS_um_22)"
    )

    for bar, val in zip(bars, valores):
        ax.annotate(f"{val:,}", xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 4), textcoords="offset points", ha="center", fontsize=9)

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "grafica_filtro_um22_por_anio.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 2 — Convergencia con el "maestro" tras dedup cross-año (UM==22)
# Fuente: reporte_um22.md, tabla "Resultado por año" (dedup_global_um22.py)
# ───────────────────────────────────────────────────────────────────────────

def grafica_convergencia_um22():
    pre_dedup  = [1_253, 1_732, 1_241, 599, 412, 230, 243]
    post_dedup = [1_253, 1_732, 1_241, 599, 412, 230, 13]
    maestro    = [1_208, 1_755, 1_255, 604, 413, 233, 12]

    assert sum(pre_dedup) == 5_710
    assert sum(post_dedup) == 5_480
    assert sum(maestro) == 5_480
    assert sum(pre_dedup) - sum(post_dedup) == 230, "Duplicados cross-año deben ser 230"

    x = np.arange(len(YEARS))
    width = 0.27

    fig, ax = plt.subplots(figsize=(11, 6.5))
    b1 = ax.bar(x - width, pre_dedup,  width, label="Pre-dedup (filtro por archivo)", color="#C44E52")
    b2 = ax.bar(x,         post_dedup, width, label="Post-dedup global cross-año (pipeline)", color="#4C72B0")
    b3 = ax.bar(x + width, maestro,    width, label="Resultado del maestro (referencia)", color="#55A868")

    ax.set_xticks(x)
    ax.set_xticklabels(YEARS)
    ax.set_xlabel("Año")
    ax.set_ylabel("Registros")
    ax.set_title(
        "Convergencia con el maestro tras deduplicación cross-año — filtro UM==22\n"
        "Pre-dedup: 5,710 → Post-dedup: 5,480 = Maestro: 5,480 (diferencia total: 0)\n"
        "Los 230 duplicados eliminados estaban concentrados en 2026 (243 → 13; maestro: 12)"
    )

    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            ax.annotate(f"{h:,}", xy=(bar.get_x() + bar.get_width() / 2, h),
                        xytext=(0, 3), textcoords="offset points",
                        ha="center", fontsize=7, rotation=90 if h < 100 else 0)

    ax.legend(loc="upper right", fontsize=8.5)
    fig.tight_layout()
    out = os.path.join(OUT_DIR, "grafica_convergencia_um22_maestro.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 3 — Validación cruzada del pipeline NAC/RES vs. el maestro
# Fuente: reporte_um22.md §3, tabla comparativa (ENTIDAD_NAC==22 OR ENTIDAD_RES==22)
# ───────────────────────────────────────────────────────────────────────────

def grafica_validacion_nac_res():
    # "Mi resultado (pre-dedup)" − "Resultado maestro" por año
    diferencias = [2_787, -1_565, -812, -344, -23, -76, 5_954]
    duplicados_cross_anio = 5_921  # reporte_deduplicacion.md de nac_res_22 (§4 de su final.md)

    suma_diferencias = sum(diferencias)
    assert suma_diferencias == 444_278 - 438_357 == 5_921, \
        "La suma de diferencias anuales debe igualar el total de duplicados cross-año removidos"

    colors = ["#C44E52" if d > 0 else "#4C72B0" for d in diferencias]

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(YEARS, diferencias, color=colors, edgecolor="white")
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_xlabel("Año")
    ax.set_ylabel("Diferencia (mi resultado pre-dedup − maestro)")
    ax.set_title(
        "Validación cruzada NAC/RES==22 — diferencia anual frente al maestro\n"
        f"Σ diferencias = {suma_diferencias:,} = duplicados cross-año eliminados ({duplicados_cross_anio:,}) · tras dedup global, ambos totales = 438,357"
    )

    for bar, val in zip(bars, diferencias):
        ax.annotate(f"{val:+,}", xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 4 if val >= 0 else -14), textcoords="offset points",
                    ha="center", fontsize=9, fontweight="bold")

    ax.annotate(
        "2026 concentra casi toda la\nre-publicación de registros\n(+5,954 ≈ 5,921 duplicados)",
        xy=(2026, 5_954), xytext=(2024.3, 4_300),
        fontsize=8.5, color="#C44E52", ha="center",
        arrowprops=dict(arrowstyle="->", color="#C44E52"),
    )

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "grafica_validacion_nac_res_vs_maestro.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


if __name__ == "__main__":
    grafica_filtro_um22()
    grafica_convergencia_um22()
    grafica_validacion_nac_res()
    print("\nGráficas generadas y verificadas contra las cifras de reporte_um22.md (§2-§4).")
