
# Comparativa de Modelos Naive Bayes

## Resultados de Evaluación

| Modelo               |   Accuracy |   Precision |   Recall |   F1-Score |   AUC |   Log Loss | CV Accuracy   |
|:---------------------|-----------:|------------:|---------:|-----------:|------:|-----------:|:--------------|
| GaussianNB           |      0.779 |       0.763 |    0.71  |      0.736 | 0.832 |      0.786 | 0.777 ± 0.001 |
| MultinomialNB        |      0.77  |       0.759 |    0.688 |      0.722 | 0.828 |      0.523 | 0.767 ± 0.001 |
| BernoulliNB          |      0.77  |       0.715 |    0.778 |      0.746 | 0.832 |      0.522 | 0.766 ± 0.003 |
| GaussianNB_Optimized |      0.779 |       0.763 |    0.71  |      0.736 | 0.832 |      0.786 | 0.000 ± 0.000 |

## Resumen Ejecutivo

- **Mejor Accuracy**: 0.779
- **Mejor AUC**: 0.832
- **Mejor F1-Score**: 0.746
- **Modelo Recomendado**: GaussianNB
