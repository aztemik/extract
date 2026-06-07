"""
Paso 3 — Generación de gráficas de la carpeta `FINAL_CSV`
Construye visualizaciones a partir de las cifras YA VERIFICADAS y publicadas
en `reporte_concatenacion_final.md` (secciones 3-5): la composición del
archivo final consolidado de la entidad 22 (unión de los pipelines NAC/RES y
UM==22) y la verificación de integridad (ausencia de duplicados, unión
disjunta por diseño).

Cada serie de datos indica explícitamente de qué tabla del reporte proviene,
y se incluyen `assert` que comprueban que las sumas coinciden con los totales
documentados — no se reprocesa el CSV final de 62 MB / 443,837 filas.

Salida: 2 archivos PNG guardados en esta misma carpeta (`FINAL_CSV/`).
"""

import os

import matplotlib.pyplot as plt

OUT_DIR = os.path.dirname(__file__)


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 1 — Composición del archivo final consolidado (entidad 22)
# Fuente: reporte_concatenacion_final.md §5, bloque "Composición del archivo"
# ───────────────────────────────────────────────────────────────────────────

def grafica_composicion_final():
    # NOTA DE CONFLICTO DETECTADO (ver final.md / jerarquia.md): el reporte
    # redondea estos pesos como "98.76%" y "1.24%", pero el cálculo preciso
    # sobre los totales YA VERIFICADOS (438,357 + 5,480 = 443,837) da
    # 98.7653...% y 1.2347...%, que redondean a 98.77% / 1.23% — un desfase
    # de 0.01 pp respecto al reporte (probablemente truncamiento/transcripción
    # manual). Aquí se grafica el porcentaje calculado directamente desde las
    # cifras absolutas (ya verificadas), que es la fuente más confiable.
    categorias = [
        "NAC/RES == 22\n(nacidos o residentes en Qro.)",
        "UM == 22\n(foráneos atendidos en Qro.)",
    ]
    valores = [438_357, 5_480]

    assert sum(valores) == 443_837, "No coincide con el total del archivo final"
    porcentajes = [round(v / 443_837 * 100, 2) for v in valores]
    assert porcentajes == [98.77, 1.23], "Porcentaje recalculado inesperado"

    colores = ["#4C72B0", "#DD8452"]

    fig, ax = plt.subplots(figsize=(9, 6))
    wedges, _, autotexts = ax.pie(
        valores, labels=categorias, colors=colores, startangle=90,
        autopct=lambda p: f"{p:.2f}%\n({int(round(p / 100 * 443_837)):,})",
        pctdistance=0.7, textprops={"fontsize": 9.5},
    )
    for at in autotexts:
        at.set_fontsize(9)
        at.set_color("white")
        at.set_fontweight("bold")

    ax.set_title(
        "Composición del archivo final consolidado — entidad 22 (Querétaro)\n"
        "COVID19MEXICO_entidad22_final.csv · 443,837 filas · 43 columnas\n"
        "(unión disjunta por diseño de los dos pipelines paralelos)"
    )

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "grafica_composicion_final.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


# ───────────────────────────────────────────────────────────────────────────
# Gráfica 2 — Verificación de integridad: análisis de duplicados
# Fuente: reporte_concatenacion_final.md §4, tabla "Paso 2 — Análisis de duplicados"
# ───────────────────────────────────────────────────────────────────────────

def grafica_verificacion_integridad():
    etiquetas = ["Filas analizadas", "Duplicados\nencontrados", "Filas únicas"]
    valores = [443_837, 0, 443_837]
    colores = ["#4C72B0", "#C44E52", "#55A868"]

    assert valores[0] - valores[1] == valores[2] == 443_837, \
        "Filas únicas debe ser igual a filas analizadas (0 duplicados)"

    fig, ax = plt.subplots(figsize=(8.5, 6))
    bars = ax.bar(etiquetas, valores, color=colores, width=0.5, edgecolor="white")
    ax.ticklabel_format(style="plain", axis="y")
    ax.set_ylim(0, 480_000)
    ax.set_ylabel("Registros (ID_REGISTRO)")
    ax.set_title(
        "Verificación de integridad — paso2_analisis_duplicados.py\n"
        "443,837 filas analizadas · 0 duplicados (0.0000 %) · INTEGRIDAD OK\n"
        "Confirma que la unión NAC/RES + UM==22 es disjunta por diseño"
    )

    for bar, val in zip(bars, valores):
        ax.annotate(f"{val:,}", xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 4), textcoords="offset points", ha="center",
                    fontsize=11, fontweight="bold")

    ax.annotate(
        "0 duplicados → ningún ID_REGISTRO\nse repite entre ambos pipelines\n"
        "(NAC/RES excluye por definición\nlo que UM==22 exige)",
        xy=(1, 0), xytext=(1, 180_000),
        ha="center", fontsize=8.5, color="#C44E52",
        arrowprops=dict(arrowstyle="->", color="#C44E52"),
    )

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "grafica_verificacion_integridad.png")
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print(f"[OK] {out}")


if __name__ == "__main__":
    grafica_composicion_final()
    grafica_verificacion_integridad()
    print("\nGráficas generadas y verificadas contra las cifras de reporte_concatenacion_final.md (§3-§5).")
