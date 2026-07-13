# Retomar aquí — Bitácora de sesión (Predicción de Neumonía)

> **Rol de este archivo:** bitácora de trabajo en curso — estado de la
> sesión, próximo paso exacto, prompts de continuación, preguntas abiertas y
> conceptos que ya se explicaron (para no repetirlos). **No contiene hechos
> concluidos del proyecto** — esos viven todos en
> [`producto2_brief.md`](producto2_brief.md), organizado según la estructura
> del entregable de Classroom (Objetivo, I, II, III).
>
> Regla de mantenimiento: cuando algo pasa de "decisión pendiente" a
> "decisión tomada", se documenta en `producto2_brief.md` bajo el inciso que
> corresponda — no se duplica aquí.

---

## Dónde quedé

**El proyecto está completo — las 3 secciones (I, II, III) tienen
resultados reales, ejecutados y documentados en `producto2_brief.md`.**

- Sección II: `entrenamiento.py` ejecutado — 3 algoritmos (Árbol de
  Decisión, Random Forest, KNN), baseline + optimizado. Ganador: **Árbol de
  Decisión optimizado** (Recall 67.56%, F1 25.76%).
- Sección III: `no_supervisado.py` ejecutado — 4 algoritmos (K-Means, PCA,
  Isolation Forest, Apriori), cada uno con baseline + optimizado y
  cross-validación posterior contra `NEUMONIA` real (sin usarla como
  input). Los 4 convergen en el mismo perfil de riesgo (adulto mayor +
  diabetes + hipertensión) que ya había señalado la Sección II —
  documentado en detalle en `producto2_brief.md`.

**Siguiente paso:** redactar el documento final para Classroom (.docx) usando
`producto2_brief.md` como fuente. El prompt para pedirle esto a otra IA ya
está armado en [`prompt_documentacion.md`](prompt_documentacion.md) — listo
para copiar/pegar. Las 7 gráficas de `graficas_no_supervisado/` están listas
para insertar (la IA que reciba el prompt solo debe dejar el placeholder con
el nombre del archivo, no inventar la imagen — el usuario las pega él mismo
después).

**Nota de entorno (resuelta):** el proyecto tiene un venv propio en
`/home/pol/Documentos/garita/.venv` (pandas, polars, scikit-learn y
`mlxtend` instalados ahí — `mlxtend` se agregó en esta sesión para
Apriori). Los scripts (`transformacion.py`, `entrenamiento.py`,
`no_supervisado.py`) resuelven sus rutas de archivo con
`Path(__file__).parent`, así que corren igual sin importar el directorio de
trabajo desde el que se invoquen.

## Pendientes de esta sesión

1. **Links de GitHub — subida pendiente de confirmar con el usuario.**
   `producto2_brief.md` tiene URLs completas a `limpieza.py`,
   `transformacion.py`, `entrenamiento.py`, `no_supervisado.py` bajo
   `https://github.com/aztemik/extract/blob/main/producto2/...`. La carpeta
   `producto2/` todavía no está subida a ese repo (`git status` la marca
   `?? producto2/`), así que esos links no van a resolver hasta hacer
   commit + push de los scripts. **Decisión de esta sesión:** se amplió el
   `.gitignore` raíz (`producto2/**/*.csv`, `producto2/**/*.parquet`,
   `producto2/**/*.arff`) para no subir ningún dataset pesado — por eso ya
   no hay link de GitHub a `neumonia_transformado.arff` en el brief, se
   referencia solo como ruta local. Falta: hacer el commit + push real de
   `producto2/` (scripts .py, .md, gráficas, `.gitignore`) para que los
   links de código sí resuelvan.
2. **Comparación con Weka — pendiente de resultados.** El usuario va a
   correr J48, RandomForest e IBk en Weka (entregable distinto al de
   Classroom) sobre `neumonia_transformado.arff` y luego va a compartir
   capturas/resultados. Cuando lleguen: analizar y agregar el reporte real
   a `producto2_brief.md` bajo "Comparación con Weka" (actualmente marcado
   **PENDIENTE**, sección II) — reemplazar el marcador de pendiente por
   HECHO con las cifras reales, no antes.
   - Ya resuelto en esta sesión: el CSV plano (`neumonia_transformado_weka.csv`)
     hacía que Weka infiriera `NEUMONIA` como numérica (por eso J48 y los
     demás clasificadores aparecían en gris) — se generó
     `neumonia_transformado.arff` con los tipos declarados explícitamente
     (nominal para las 12 banderas binarias + `NEUMONIA`, numeric para
     `EDAD`, `Días sin atención`, `totalComorbilidades`,
     `riesgoMetabolico`) para evitar ese problema.
   - También se detectó y corrigió un error de configuración: el usuario
     tuvo el combo "Class" de Weka apuntando a `adultoMayor` (última
     columna del ARFF) en vez de `NEUMONIA`, lo que daba 100% accuracy
     falso (el árbol solo estaba re-descubriendo la definición de
     `adultoMayor = EDAD >= 60`, no prediciendo neumonía real).

---

## Archivos del proyecto

| Archivo | Qué es |
|---|---|
| `CLAUDE.md` | Instrucciones de proyecto que Claude Code carga automáticamente al abrir esta carpeta — explica el rol de cada .md y la regla de mantenerlos actualizados, sin que haya que repetirlo en cada chat nuevo. |
| `producto2_brief.md` | **Hechos concluidos**, organizados según la rúbrica de Classroom. Fuente principal para redactar el PDF entregable. |
| `retomar_aqui.md` | Este archivo — estado de sesión, próximos pasos. |
| `datos_finales_csv/neumonia_limpio.csv` | Dataset limpio, punto de partida de `transformacion.py`. 441,959 registros · 14 columnas. |
| `transformacion.py` | Script del Paso 4-5 (I.a, I.c, I.d) — ya ejecutado, no tocar. |
| `datos_finales_csv/neumonia_transformado.parquet` | Dataset transformado (Sección I). 441,959 registros · 16 columnas. |
| `entrenamiento.py` | Script de la Sección II (split, min-max, 3 algoritmos, baseline+optimizado) — ya ejecutado, no tocar. |
| `resultados_entrenamiento.csv` | Salida de `entrenamiento.py`: TP/TN/FP/FN y métricas de las 6 corridas. |
| `analisis_neumonía.md` | Documento de análisis paso a paso (detalle narrativo). |
| `limpieza.py` | Script del Paso 3 (ya ejecutado, no tocar). |
| `Proceso General.pdf` | Plantilla de referencia del maestro (proyecto ejemplo: mortalidad COVID). |
| `0302 Aprendizaje supervisado.pdf` | Teoría de algoritmos supervisados (KNN, SVM, redes neuronales, árboles, métodos probabilísticos). |
| `Aprendizaje no supervisado.pdf` | Teoría de algoritmos no supervisados — ya revisado y aplicado en la Sección III. |
| `prompt_entrenamiento.md` | Prompt usado para la Sección II (ya aplicado). |
| `no_supervisado.py` | Script de la Sección III (K-Means, PCA, Isolation Forest, Apriori — baseline+optimizado) — ya ejecutado, no tocar. |
| `graficas_no_supervisado/` | 7 gráficas PNG de la Sección III, listas para el PDF final. |
| `resultados_kmeans_perfiles.csv` | Perfil de los 4 clusters de K-Means (medias por variable + tasa NEUMONIA). |
| `resultados_apriori_neumonia.csv` | Las 14 reglas de asociación hacia NEUMONIA (soporte, confianza, lift). |

---

## Próxima sesión — instrucción exacta para continuar

El proyecto está completo. Si se retoma, es para redactar/ajustar el PDF
final o revisar algún detalle puntual. Decirle a Claude:

> "Continuamos el proyecto de predicción de neumonía. Lee `retomar_aqui.md`
> y `producto2_brief.md` — las 3 secciones (I, II, III) ya están hechas y
> verificadas con resultados reales. Ayúdame a [redactar el PDF final /
> ajustar tal sección / lo que corresponda]."

---

## Preguntas abiertas para el maestro (opcionales, no bloquean el avance)

1. Para `riesgoMetabolico`: el maestro dejó "¿?" en su propia plantilla —
   confirmar que suma (igual que `totalComorbilidades`) es una
   interpretación aceptable.
2. Confirmar que está bien que `Días sin atención` se trate igual que
   `EDAD` (numérica, normalizada solo para KNN) aunque no aparezca en la
   plantilla de referencia del maestro (su proyecto de mortalidad no tiene
   esta variable).

---

## Conceptos clave que no hay que volver a explicar

**¿Por qué el algoritmo "entiende" la codificación?**
Tú defines la codificación (ej. `adultoMayor=1` para 60+ años). El algoritmo
aprende la relación solo, comparando los registros donde `adultoMayor=1` con
los que tienen `NEUMONIA=1`. No le dices "adultoMayor=1 significa riesgo
alto" — lo descubre de los datos de entrenamiento.

**¿Por qué no se eliminaron duplicados en la limpieza?**
Al reducir de 44 a 14 columnas, pacientes distintos comparten el mismo
perfil. Eliminarlos hubiera quitado ~395,000 registros válidos. No son
duplicados reales.

**¿Qué es Parquet?**
Formato binario columnar, más rápido y ligero que CSV. Se puede leer/analizar
igual que un CSV con Polars o Pandas. Preserva los tipos de dato (int, float,
string).

**¿Qué es One-Hot-Encoding y por qué no se usa aquí?**
Crea una columna binaria (0/1) por cada categoría de una variable nominal sin
orden. No se confunde con min-max: min-max reescala una variable numérica a
un rango continuo (ej. 0.72), OHE crea columnas estrictamente 0 o 1. No se
necesita en este proyecto porque `EDAD` y `Días sin atención` se dejan
numéricas (el árbol encuentra el corte solo) y `totalComorbilidades` /
`riesgoMetabolico` son ordinales, no categóricas sin orden.

**¿`adultoMayor` es la versión normalizada (min-max) de EDAD?**
No — son dos transformaciones distintas y no relacionadas: `adultoMayor` es
ingeniería de características (indicador binario por umbral, inciso I.d),
min-max es escalamiento (reescala `EDAD` completa a un rango continuo,
preservando orden y distancias relativas, inciso I.b).

**¿Cuándo se obtienen Accuracy, Recall, F1, etc.?**
En la Sección II.d, después de entrenar (II.c.i) y predecir sobre el
conjunto de prueba (II.c.ii). Python los calcula automáticamente con
scikit-learn.

**¿Por qué Recall es la métrica más importante aquí?**
El dataset tiene 94.5% de casos SIN neumonía. Un modelo que siempre diga
"NO" tendría 94.5% de Accuracy pero no detectaría ningún caso real. Recall
mide cuántos casos de neumonía el modelo sí detectó — eso es lo que importa
clínicamente.

**¿Qué debo obtener en Entrenamiento / Predicción / Evaluación (II.c-d)?**
Elementos genéricos, iguales para los 3 algoritmos:

| Elemento | Qué es | Para qué sirve |
|---|---|---|
| `X_train`, `X_test` | Variables predictoras, separadas 70%/30%. | Entrenar y probar con datos que el modelo no vio. |
| `y_train`, `y_test` | `NEUMONIA` correspondiente a esas mismas filas. | `y_train` enseña la relación real; `y_test` compara contra la predicción. |
| `y_pred` | Lo que predice cada modelo sobre `X_test`. | Se compara contra `y_test` para la matriz de confusión. Un `y_pred` distinto por algoritmo. |
| TP, TN, FP, FN | Matriz de confusión. | Base de Accuracy, Precision, Recall, F1. Una matriz por algoritmo. |
| `feature_importances_` | Qué tanto usó el modelo cada variable. | Nativo en Árbol y Random Forest. KNN no lo tiene — documentar la limitación, no inventar un valor. |

Ver `prompt_entrenamiento.md` para el prompt listo de la Sección II.

**¿`max_depth=12` limita registros?**
No. Usa las mismas 309,371 filas de `X_train`. Limita cuántas preguntas
seguidas (niveles) puede hacer el árbol antes de llegar a una hoja —
profundidad ilimitada deja que cada hoja tenga uno o pocos pacientes
(memoriza ruido); con el límite, el árbol se queda con los cortes más
generales.

**¿Qué hace exactamente `class_weight='balanced'`?**
Calcula un peso por clase: `n_total / (n_clases × n_registros_de_esa_clase)`.
Con 94.5%/5.5%, `NEUMONIA=SI` pesa ~9.1 y `NEUMONIA=NO` ~0.53 (~17x más
peso para el caso de neumonía). Ese peso se mete en la fórmula de impureza
(Gini) que el árbol usa en cada corte — no toca `X` ni `y`, ni agrega ni
quita filas.

**¿Qué significa "los errores sobre la clase minoritaria cuestan más"?**
Sin pesos, un corte que falla 50 casos de neumonía pero acierta 1000 sanos
parece "bueno" en términos absolutos. Con el peso ~17x, esos 50 errores
cuentan como si fueran ~850 — el árbol deja de ignorar a la clase minoritaria
al elegir sus cortes.

**¿`class_weight='balanced'` es lo mismo que SMOTE u otra forma de
"inflar" los datos?**
No. SMOTE genera registros sintéticos nuevos de la clase minoritaria;
`class_weight` no crea, duplica ni elimina ningún registro — solo cambia
cuánto pesa cada error ya existente dentro de la fórmula de optimización del
árbol. El dataset de entrada es idéntico en baseline y en optimizado.

**¿Los pesos de `class_weight` afectan cómo se calculan Accuracy/Recall/F1
en la evaluación?**
No. Los pesos solo entran en `.fit(X_train, y_train)`. `predict(X_test)` y
todas las métricas se calculan sin ponderar, igual que en el baseline — por
eso la comparación baseline vs. optimizado es válida (misma vara de medir).

**¿Se puede objetar que optimizar hiperparámetros para subir el Recall es
"manipular" el resultado?**
No, porque (a) es una técnica documentada en la literatura de clasificación
desbalanceada, no un truco ad-hoc; (b) no toca los datos ni las variables,
solo los hiperparámetros del algoritmo, que es exactamente lo que pide el
punto de rúbrica "explicar la optimización del modelo"; y (c) el resultado
se reporta completo, incluyendo el trade-off (Precision baja de 31.42% a
15.91%) — no se ocultan los costos de la optimización, solo se argumenta por
qué el trade-off es preferible clínicamente (ver `producto2_brief.md`,
Árbol de Decisión, inciso e).

**¿La misma justificación aplica a Random Forest y KNN, o hay que
argumentar cada uno distinto?**
El principio de fondo es el mismo en los 3 (los hiperparámetros optimizados
no tocan `X`/`y` ni las variables) y ya está documentado en cada inciso e)
de `producto2_brief.md`. La única diferencia real es KNN: ahí el resultado
optimizado empeoró (Recall 9.11% → 6.45%), así que el argumento no es "por
qué mejoró" sino "por qué es válido reportar que empeoró" — honestidad
metodológica más evidencia de una limitación estructural real del algoritmo
(sin equivalente a `class_weight`). Detalle completo ya en el inciso e) de
cada algoritmo — no repetir aquí.
