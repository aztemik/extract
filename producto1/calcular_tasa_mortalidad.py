"""
Calcula la tasa de mortalidad (general, hombres, mujeres) para el año 2020
a partir del dataset 14_MUNICIPIO_RES_COMPLETO_DIAS.csv (producto1).

Numerador: defunciones de 2020 (FECHA_DEF con año 2020) cuyo paciente RESIDE
en Querétaro (ENTIDAD_RES = "QUERÉTARO"), desglosadas por SEXO (HOMBRE/MUJER).

¿Por qué filtrar por ENTIDAD_RES y no usar todo el dataset?
El dataset está delimitado por ENTIDAD_UM = Querétaro (unidad médica que
atendió al paciente), no por residencia: incluye personas que viven en otros
estados pero fueron atendidas en Querétaro, y excluye a residentes de
Querétaro atendidos fuera. La población del denominador (INEGI) es POBLACIÓN
RESIDENTE, así que para que la tasa sea consistente (numerador y denominador
referidos a la misma población) el numerador debe filtrarse también por
residencia: ENTIDAD_RES = "QUERÉTARO".

Denominador: población de Querétaro 2020 (Censo de Población y Vivienda 2020,
INEGI), filtro aplicado por el usuario sobre
https://www.inegi.org.mx/temas/estructura/

Fórmula utilizada (tasa bruta de mortalidad, estándar demográfico):
    Tasa = (defunciones / población) * 1000
expresada en "defunciones por cada 1,000 habitantes".
"""

import csv

CSV_PATH = "14_MUNICIPIO_RES_COMPLETO_DIAS.csv"
ENTIDAD_RES_OBJETIVO = "QUERÉTARO"

# Población de Querétaro 2020 (INEGI, Censo de Población y Vivienda 2020,
# filtro aplicado por el usuario sobre https://www.inegi.org.mx/temas/estructura/)
POBLACION = {
    "TOTAL": 2_368_467,
    "HOMBRE": 1_156_820,
    "MUJER": 1_211_647,
}

CONSTANTE = 1_000  # defunciones por cada 1,000 habitantes

def contar_defunciones_2020(ruta_csv):
    conteo = {"TOTAL": 0, "HOMBRE": 0, "MUJER": 0}
    with open(ruta_csv, newline="", encoding="utf-8") as f:
        lector = csv.DictReader(f)
        for fila in lector:
            fecha_def = fila["FECHA_DEF"]
            if fecha_def[:4] == "2020" and fila["ENTIDAD_RES"] == ENTIDAD_RES_OBJETIVO:
                conteo["TOTAL"] += 1
                conteo[fila["SEXO"]] += 1
    return conteo


def calcular_tasa(defunciones, poblacion, constante=CONSTANTE):
    return (defunciones / poblacion) * constante


def main():
    defunciones = contar_defunciones_2020(CSV_PATH)

    print(f"=== Defunciones 2020 de residentes de {ENTIDAD_RES_OBJETIVO} (dataset producto1) ===")
    for clave in ("TOTAL", "HOMBRE", "MUJER"):
        print(f"{clave}: {defunciones[clave]}")

    print("\n=== Población de Querétaro 2020 (INEGI) ===")
    for clave in ("TOTAL", "HOMBRE", "MUJER"):
        print(f"{clave}: {poblacion_str(POBLACION[clave])}")

    print(f"\n=== Tasa de mortalidad 2020 (defunciones por cada {CONSTANTE:,} habitantes) ===")
    etiquetas = {"TOTAL": "General", "HOMBRE": "Hombres", "MUJER": "Mujeres"}
    for clave in ("TOTAL", "HOMBRE", "MUJER"):
        tasa = calcular_tasa(defunciones[clave], POBLACION[clave])
        print(f"{etiquetas[clave]}: {tasa:.4f} ({defunciones[clave]} / {POBLACION[clave]} * {CONSTANTE})")


def poblacion_str(numero):
    return f"{numero:,}"


if __name__ == "__main__":
    main()
