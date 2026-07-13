# Prompt — Redacción del documento final (.docx) para Classroom

> Prompt listo para copiar/pegar en otra IA (Claude) para que redacte el
> documento entregable completo a partir de `producto2_brief.md`. Yo le voy
> a pasar `producto2_brief.md` como archivo adjunto junto con este prompt.
> Después voy a pegar yo mismo las 7 imágenes de `graficas_no_supervisado/`,
> así que la IA solo debe dejar los espacios marcados para esas, no
> inventar contenido visual. La portada sí la genera la IA (datos exactos
> abajo).

---

> Soy estudiante de la materia de Extracción de Conocimiento en Bases de
> Datos (ECBD) y necesito que redactes el documento final de mi caso de
> estudio (predicción de neumonía en pacientes COVID-19, Querétaro) para
> entregar en Classroom. Te adjunto `producto2_brief.md`, que contiene
> **todos los hechos, decisiones, resultados y cifras ya verificados** de mi
> proyecto — es tu única fuente de verdad. No inventes cifras, resultados ni
> conclusiones que no estén ahí.
>
> ## Estructura obligatoria
>
> Sigue exactamente el orden de `producto2_brief.md`: Objetivo → I.
> Preparación de la data (a, b, c, d) → II. Aprendizaje supervisado (Árbol
> de Decisión, Random Forest, KNN) → III. Aprendizaje no supervisado
> (K-Means, PCA, Isolation Forest, Apriori). Respeta los incisos tal como
> están (a, b, c, d, f, etc.) — son los que pide la rúbrica de Classroom.
>
> **Si encuentras algo marcado como "Estado: PENDIENTE" en el brief (por
> ejemplo, la comparación con Weka), NO lo incluyas en este documento.**
> Esa sección se agrega después, en otra ronda, cuando tenga los resultados.
>
> ## Formato del archivo
>
> Entrégamelo como archivo **.docx** (Word), no PDF ni Markdown — lo voy a
> seguir editando yo mismo después de que me lo pases.
>
> ## Portada e índice
>
> **Página 1 — portada**, centrada, con este contenido exacto (respeta el
> orden y el texto tal cual, es la plantilla oficial de mi universidad):
>
> ```
> UNIVERSIDAD TECNOLÓGICA DE PUEBLA
>
> EXTRACCIÓN DE CONOCIMIENTO EN BASE DE DATOS
>
> DIVISIÓN DE TECNOLOGÍAS DE LA INFORMACIÓN
>
> Producto II
>
> NOMBRE DEL ALUMNO(A):
> GONZALEZ RAMIREZ IVAN
>
> NOMBRE DE LA PROFESOR (A):
> JOSÉ FRANCISCO ESPINOSA GARITA
>
> JULIO 12 DE 2026
> ```
>
> **Página 2 — índice/tabla de contenido.** Usa estilos de título de Word
> (Heading 1 para Objetivo / I / II / III, Heading 2 para cada inciso a-f y
> cada algoritmo) en todo el documento, e inserta un campo de **Tabla de
> Contenido automática de Word** (no una lista de texto escrita a mano) —
> así puedo darle clic derecho → "Actualizar campo" si muevo algo después.
> El índice debe bajar hasta el nivel de detalle de cada algoritmo y cada
> inciso (a, b, c, d, e, f) para que el maestro encuentre rápido cualquier
> tema.
> - El título "Weka" o "Comparación con Weka" **no debe aparecer en el
>   índice todavía** porque esa sección no va en este documento (ver más
>   abajo) — cuando la agregue en otra ronda, se actualizará el campo.
> - El contenido del cuerpo del documento (a partir de "Objetivo del caso
>   de estudio") debe empezar a numerarse en el pie de página desde la
>   **página 4** — es decir, portada e índice no llevan número visible; el
>   primer número que se ve en el pie de página es el de la página del
>   Objetivo. Usa un salto de sección para que el conteo de página en el
>   pie reinicie ahí.
>
> ## Imágenes
>
> No generes ni inventes ninguna imagen, gráfica o tabla visual — yo voy a
> pegar los archivos reales después. En cada lugar donde vaya una figura,
> deja un marcador de texto con este formato exacto:
>
> ```
> [IMAGEN AQUÍ: nombre_del_archivo.png]
> Figura N. <pie de imagen que redactes tú, resumiendo qué muestra la
> gráfica, basado en el análisis correspondiente en producto2_brief.md>
> ```
>
> Usa exactamente estos 7 nombres de archivo (son los únicos que existen),
> en el lugar del documento donde `producto2_brief.md` los menciona:
>
> 1. `01_pca_varianza_explicada.png`
> 2. `02_pca_scatter_neumonia_real.png`
> 3. `03_kmeans_codo.png`
> 4. `04_kmeans_clusters_pca.png`
> 5. `05_isolation_forest_scores.png`
> 6. `06_isolation_forest_pca.png`
> 7. `07_apriori_reglas_neumonia.png`
>
> No agregues imágenes en la Sección II (Árbol de Decisión, Random Forest,
> KNN) — ahí solo hay tablas de resultados (TP/TN/FP/FN, métricas), no
> gráficas generadas.
>
> ## Código fuente (GitHub)
>
> `producto2_brief.md` ya incluye, al inicio de cada sección, la URL
> completa de GitHub al script correspondiente (por ejemplo
> `https://github.com/aztemik/extract/blob/main/producto2/entrenamiento.py`).
> Cópialas tal cual, como hipervínculo, en la sección que corresponda del
> documento — no las modifiques ni inventes rutas nuevas.
>
> ## Tono
>
> Quiero que el documento suene como lo escribí yo, un estudiante
> universitario: en **primera persona** ("decidí", "me di cuenta",
> "elegí este algoritmo porque..."), con un tono **informal pero
> profesional** — cercano, sin ser relajado de más, sin sonar a paper
> académico ni a reporte corporativo genérico. Evita frases robotizadas
> tipo "en este documento se procederá a..."; mejor algo como "para esta
> parte del proyecto decidí usar...".
>
> ## Dudas
>
> Si algo en `producto2_brief.md` no está claro, falta contexto, o ves un
> hueco en la estructura, pregúntame antes de rellenarlo con algo
> inventado.
