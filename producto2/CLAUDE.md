# producto2 — Caso de estudio: predicción de neumonía COVID-19 (Querétaro)

Trabajo para la materia de Extracción de Conocimiento en Bases de Datos
(ECBD). Antes de hacer cualquier cosa en esta carpeta, lee en este orden:

1. `producto2_brief.md` — **hechos concluidos**: decisiones ya tomadas con su
   justificación, resultados de código ya ejecutado y verificado. Sigue
   exactamente la estructura del entregable de Classroom: Objetivo → I.
   Preparación de la data (a-d) → II. Aprendizaje supervisado (3 algoritmos)
   → III. Aprendizaje no supervisado (4 categorías). Es la fuente para
   redactar el PDF final.
2. `retomar_aqui.md` — **bitácora de sesión**: en qué quedó el trabajo,
   próximo paso exacto, prompts de continuación, preguntas abiertas para el
   maestro, glosario de conceptos ya explicados (para no repetirlos).

## Regla de actualización — obligatoria, no opcional

Cada vez que se ejecute código o se cierre una decisión en esta carpeta:

- Si algo pasa de "pendiente" a "hecho/verificado" → actualiza
  `producto2_brief.md` bajo el inciso que corresponda (marca **Estado:
  HECHO** con la evidencia numérica real de la ejecución — no inventar
  cifras).
- Si cambia el estado general de la sesión (qué script se corrió, qué sigue)
  → actualiza `retomar_aqui.md` (sección "Dónde quedé" y la tabla de
  archivos).
- **Nunca dupliques contenido entre los dos archivos.** `producto2_brief.md`
  es hechos; `retomar_aqui.md` es todo lo demás (bitácora, próximos pasos,
  preguntas abiertas). Si algo se concluye estando en `retomar_aqui.md`,
  muévelo a `producto2_brief.md` en vez de dejarlo en ambos.

## Entorno de ejecución

Usar el intérprete del venv del proyecto:
`/home/pol/Documentos/garita/.venv/bin/python3` (pandas, polars y
scikit-learn instalados ahí). Los scripts de esta carpeta resuelven sus
rutas de archivo relativas a su propia ubicación (`Path(__file__).parent`),
así que funcionan sin importar el directorio de trabajo desde el que se
invoquen.

## Variables ya decididas (no reabrir sin evidencia nueva)

- `TIPO_PACIENTE` se excluye del modelo (fuga de datos confirmada).
- `TABAQUISMO` se conserva (señal débil pero conocida al diagnóstico, no es
  fuga de datos).
- Algoritmos supervisados: Árbol de Decisión, Random Forest, KNN.
- Normalización min-max solo sobre `EDAD`, `Días sin atención`,
  `totalComorbilidades`, `riesgoMetabolico`; se ajusta (`fit`) solo con
  `X_train`, después del split 70/30 — nunca sobre el dataset completo.
