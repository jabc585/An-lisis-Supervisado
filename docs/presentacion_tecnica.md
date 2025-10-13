# Presentación Técnica

## 1. Objetivos Técnicos
- Desarrollar y evaluar modelos de clasificación supervisada.
- Comparar desempeño entre modelos base y seleccionar candidatos para producción.
- Integrar el modelo en el stack actual (backend + frontend).

## 2. Stack y Estructura
- Lenguaje: Python.
- Frontend: `frontend/` (Streamlit en `frontend/app.py`).
- Backend: `backend/` (API y lógica de inferencia en `backend/app/`).
- Experimentación: `notebooks/`.
- Artefactos: `models/`.
- Documentación y figuras: `docs/` y `docs/plots/`.

## 3. Datos y Preprocesado
- Ingesta y visualización: `frontend/app.py` despliega tabla y métricas básicas.
- Limpieza/transformaciones: documentadas en `notebooks/02_Modelo_Base.ipynb`.
- Exportación de artefactos: `notebooks/05_Export_Modelo.ipynb`.

## 4. Modelos Evaluados y Artefactos
En `models/` se incluyen:
- `decision_tree_model_base.pkl`, `gradient_boosting_model_base.pkl`, `knn_model_base.pkl`, `logistic_regression_model_base.pkl`, `naive_bayes_model_base.pkl`, `random_forest_model_base.pkl`, `xgboost_model_base.pkl`.
- Resultados comparativos: `model_comparison_results_base.csv`.

## 5. Métricas y Visualizaciones
- Comparación AUC: `docs/plots/model_comparison_auc.png`.
- Curvas ROC: `docs/plots/roc_<modelo>_base.png`.
- Matrices de confusión: `docs/plots/cm_<modelo>_base.png`.
- Importancias de variables: `docs/plots/feature_importances_base.png`.

## 6. Evaluación y Selección
- Criterios: AUC/ROC, estabilidad, costo de inferencia, interpretabilidad.
- Ensambles (RF/GB/XGB) tienden a mayor AUC; Regresión Logística aporta interpretabilidad y ligereza.

## 7. Integración y Despliegue
- Backend sirve el modelo cargando el artefacto `.pkl` y exponiendo un endpoint de predicción.
- Frontend (Streamlit) consume la API o ejecuta inferencia local según configuración.
- Artefactos versionados en `models/` y reproducibles desde `notebooks/`.

## 8. Reproducibilidad y MLOps
- Fijar semillas y registrar versiones de librerías.
- Mantener `model_comparison_results_base.csv` como fuente de verdad de resultados.
- Pipeline recomendado: entrenamiento → validación → exportación → test → despliegue → monitoreo.

## 9. Próximos Pasos Técnicos
- Búsqueda de hiperparámetros y validación cruzada estratificada.
- Curvas PR y ajuste de umbral según objetivo de negocio.
- Monitoreo de drift y retraining programado.

## 10. Anexos
- Artefactos: `models/`
- Figuras: `docs/plots/`
- Resultados: `models/model_comparison_results_base.csv`
