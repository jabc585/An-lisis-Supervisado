# Presentación de Negocio

## 1. Resumen Ejecutivo
Proyecto de clasificación para apoyar decisiones y priorización automática. Se evaluaron múltiples modelos y se propone adoptar el que optimice valor de negocio con riesgo controlado.

## 2. Problema y Objetivo
- Problema: clasificar casos con alta precisión para reducir reprocesos y mejorar experiencia.
- Objetivo: aumentar AUC/ROC y ajustar umbral según meta (precisión/recall/beneficio).

## 3. Beneficios Esperados
- Eficiencia operativa: automatización y priorización.
- Calidad: menos falsos positivos/negativos que reglas manuales.
- Escalabilidad: integración sencilla con `backend/` actual y exposición a `frontend/`.

## 4. Resultados Clave (Visuales)
- Comparación general de modelos: `docs/plots/model_comparison_auc.png`
- Curvas ROC por modelo: `docs/plots/roc_<modelo>_base.png`
- Variables más influyentes: `docs/plots/feature_importances_base.png`

## 5. Recomendación
- Si el costo computacional es aceptable: ensambles (Random Forest / Gradient Boosting / XGBoost) por mayor desempeño.
- Cuando interpretabilidad y ligereza priman: Regresión Logística como baseline confiable.

## 6. Riesgos y Mitigaciones
- Sesgo y drift de datos: monitoreo periódico y alertas.
- Desbalance de clases: ajuste de umbral y métricas por segmento.
- Operación: pilotos controlados (A/B) y SLAs de calidad.

## 7. Roadmap de Implementación
1) Integración del modelo en `backend/` (endpoint de predicción).
2) Paneles de monitoreo de calidad (AUC/ROC, tasas de error).
3) Recalibración y mejora continua (ciclo MLOps).

## 8. KPIs de Negocio
- Precisión/recall en casos críticos.
- Tiempos de resolución por caso.
- Impacto económico por mejora de métricas.

## 9. Anexos
- Artefactos: `models/`
- Figuras: `docs/plots/`
