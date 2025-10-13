
# REPORTE DEL MODELO NAIVE BAYES ÓPTIMO

## 📊 Resultados del Modelo

- **Modelo Seleccionado**: GaussianNB Optimizado
- **Mejores Parámetros**: {'var_smoothing': 1e-05}
- **Accuracy**: 0.779
- **AUC**: 0.832
- **Mejor Score CV**: 0.777

## 🏗️ Características Utilizadas

### Numéricas:
Age, Flight_Distance

### Categóricas:
Gender, Customer_Type, Type_of_Travel, Class

### Total de características después del preprocesamiento: 7

## 📈 Métricas de Evaluación

### Classification Report:
              precision    recall  f1-score   support

           0       0.79      0.83      0.81     11776
           1       0.76      0.71      0.74      9005

    accuracy                           0.78     20781
   macro avg       0.78      0.77      0.77     20781
weighted avg       0.78      0.78      0.78     20781


### Matriz de Confusión:
- Verdaderos Positivos: 6394
- Verdaderos Negativos: 9792
- Falsos Positivos: 1984
- Falsos Negativos: 2611

## 💾 Artefactos Guardados

1. **Modelo completo**: optimized_gaussian_nb_model.pkl
2. **Imputador numérico**: numerical_imputer.pkl
3. **Imputador categórico**: categorical_imputer.pkl
4. **Escalador**: scaler.pkl
5. **Visualizaciones**: 
   - optimized_model_evaluation.png (matriz de confusión y curva ROC)
   - feature_importance.png (importancia de características)

## 🎯 Recomendaciones

Este modelo GaussianNB optimizado con var_smoothing=1e-05 
es el que mostró mejor rendimiento en la evaluación comparativa.

**Ventajas:**
- Alto accuracy y AUC
- Modelo simple y rápido para inferencia
- Buen balance entre precisión y recall

**Limitaciones:**
- Asume independencia condicional entre características
- Puede no capturar relaciones complejas entre variables
