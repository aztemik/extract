# Prompt — Desarrollo de entrenamiento y evaluación (3 algoritmos)

> Prompt listo para copiar/pegar cuando se vaya a pedir a una IA que escriba el script de
> entrenamiento/evaluación (Pasos 6-12). Contexto completo de las decisiones en
> `retomar_aqui.md` → secciones "Actualización: 3 algoritmos" y "Qué debo obtener en
> Entrenamiento / Predicción / Evaluación".

---

> Trabajo en un proyecto de clasificación binaria (predicción de neumonía en pacientes
> COVID-19, variable objetivo `NEUMONIA`). Antes de escribir código, lee `retomar_aqui.md` y
> `producto2_brief.md` en esta carpeta para el contexto completo, y `Proceso General.pdf` y
> `0302 Aprendizaje supervisado.pdf` para la referencia del proceso y la teoría de los
> algoritmos que pide el maestro.
>
> Necesito entrenar y comparar 3 algoritmos sobre el mismo `X_train`/`X_test`/`y_train`/`y_test`
> (ya divididos 70/30): Árbol de Decisión, Random Forest y KNN. Usa el dataset normalizado con
> min-max (ajustado solo sobre `X_train`) para los 3 — no cambia el resultado de los árboles y
> es indispensable para KNN.
>
> Para cada algoritmo necesito, por separado: `y_pred`, la matriz de confusión (TP, TN, FP,
> FN), y las métricas Accuracy, Precision, Recall y F1-Score — es necesario porque el dataset
> está desbalanceado (94.5% sin neumonía / 5.5% con neumonía), así que Accuracy sola puede
> engañar y necesito Recall/F1 para comparar de forma justa. Arma también una tabla comparativa
> final de los 3.
>
> Para Árbol de Decisión y Random Forest, obtén también `feature_importances_`. Para KNN,
> documenta explícitamente que no tiene ese atributo nativo — no lo inventes ni lo aproximes
> salvo que te pida un método alterno como importancia por permutación.
