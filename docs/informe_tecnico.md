# Informe Técnico del Proyecto de Clasificación

## 1. Contexto y Objetivo
Este proyecto implementa un sistema de clasificación supervisada. El objetivo es comparar varios modelos base y seleccionar alternativas con mejor compromiso entre desempeño y simplicidad.

## 2. Estructura Relevante del Repositorio
- `models/`: artefactos de modelos entrenados y resultados de comparación.
- `docs/plots/`: gráficas de comparación (AUC/ROC, matrices de confusión, importancias de variables).
- `notebooks/`: cuadernos de experimentación y exportación de modelos.
- `backend/` y `frontend/`: componentes de API y UI.

Rutas clave utilizadas en este informe:
- Modelos: `project-ai-clasificacion_G2/models/`
- Plots: `project-ai-clasificacion_G2/docs/plots/`

## 3. Datos y Preparación
- Fuente: dataset cargado por la aplicación; ver `frontend/app.py` para flujo de lectura y despliegue de datos.
- Preprocesamiento: limpieza y preparación estándar (según notebooks), manteniendo consistencia entre entrenamiento y evaluación.
- División: entrenamiento/validación según lo implementado en notebooks (`notebooks/02_Modelo_Base.ipynb`, `notebooks/05_Export_Modelo.ipynb`).

## 4. Modelos Evaluados
Artefactos disponibles en `models/`:
- `decision_tree_model_base.pkl`
- `gradient_boosting_model_base.pkl`
- `knn_model_base.pkl`
- `logistic_regression_model_base.pkl`
- `naive_bayes_model_base.pkl`
- `random_forest_model_base.pkl`
- `xgboost_model_base.pkl`
- Resultados tabulares: `model_comparison_results_base.csv`

## 5. Métricas y Visualizaciones
- Comparación AUC: `docs/plots/model_comparison_auc.png`
- Curvas ROC (por modelo):
  - Árbol: `docs/plots/roc_decision_tree_base.png`
  - Gradient Boosting: `docs/plots/roc_gradient_boosting_base.png`
  - KNN: `docs/plots/roc_knn_base.png`
  - Regresión Logística: `docs/plots/roc_logistic_regression_base.png`
  - Naive Bayes: `docs/plots/roc_naive_bayes_base.png`
  - Random Forest: `docs/plots/roc_random_forest_base.png`
  - XGBoost: `docs/plots/roc_xgboost_base.png`
- Matrices de confusión: `docs/plots/cm_<modelo>_base.png`
- Importancias de variables (cuando aplica): `docs/plots/feature_importances_base.png`

> Nota: Los valores numéricos detallados están en `models/model_comparison_results_base.csv`.

## 6. Hallazgos Técnicos (Resumen)
- Los ensambles (Random Forest, Gradient Boosting, XGBoost) tienden a mejor AUC/ROC que modelos simples, con mayor costo computacional.
- La regresión logística ofrece interpretabilidad y un baseline competitivo.
- La estabilidad depende del preprocesado y balance de clases.

## 7. Selección y Trade-offs
Criterios:
- Desempeño (AUC/ROC y métricas por clase cuando aplique).
- Complejidad del modelo y costo de inferencia.
- Interpretabilidad y requisitos de auditoría.
- Mantenibilidad y compatibilidad con el stack actual.

## 8. Reproducibilidad
- Artefactos versionados en `models/`.
- Notebooks para entrenamiento/exportación en `notebooks/`.
- Trazabilidad: usar `model_comparison_results_base.csv` para validar consistencia con figuras en `docs/plots/`.

## 9. Arquitectura (Alto Nivel)
```mermaid
flowchart LR
    A[Datos] --> B[Preprocesado]
    B --> C[Entrenamiento]
    C --> D[Evaluación]
    D --> E[Exportación de Modelos .pkl]
    E --> F[Backend API]
    F --> G[Frontend]
```

## 10. Próximos Pasos Técnicos
- Validación cruzada robusta y búsqueda de hiperparámetros.
- Curvas PR y análisis de umbrales.
- Monitorización de drift y rendimiento en producción.
- Pipeline de MLOps para entrenamiento continuo y despliegue.

## 11. Anexos
- Resultados: `models/model_comparison_results_base.csv`
- Plots: carpeta `docs/plots/`
- Modelos: carpeta `models/`
