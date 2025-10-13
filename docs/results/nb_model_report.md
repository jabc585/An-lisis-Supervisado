
# REPORTE DEL MODELO NAIVE BAYES ÓPTIMO

## 📊 Resultados del Modelo

- **Modelo Seleccionado**: GaussianNB Optimizado
- **Mejores Parámetros**: {'var_smoothing': 0.0004832930238571752}
- **Accuracy**: 0.779
- **AUC-ROC**: 0.832
- **Average Precision**: 0.753
- **Mejor Score CV**: 0.777
- **CV Score Mean**: 0.777 (+/- 0.001)

## 🏗️ Características Utilizadas

### Numéricas:
Age, Flight_Distance

### Categóricas:
Gender, Customer_Type, Type_of_Travel, Class

### Total de características después del preprocesamiento: 7

## 💾 Artefactos Guardados

1. **Modelo completo**: optimized_gaussian_nb_model.pkl
2. **Preprocesadores individuales**
3. **Label Encoder**: label_encoder.pkl
4. **Métricas**: nb_model_metrics.json
5. **Importancia de características**: feature_importance.csv

## 🎯 Recomendaciones

Este modelo GaussianNB optimizado con var_smoothing=0.0004832930238571752 
es adecuado para clasificación binaria de satisfacción de pasajeros.

**Ventajas:**
- Modelo simple y rápido para inferencia
- Buen balance entre precisión y recall
- Bajo riesgo de overfitting

**Limitaciones:**
- Asume independencia condicional entre características
- Puede no capturar relaciones complejas entre variables
