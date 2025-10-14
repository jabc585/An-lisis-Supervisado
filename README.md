# Sistema de Clasificación de NexusML

**Sistema de _machine learning_ para desarrollar predicciones sobre la satisfacción de los clientes de las aerolineas, utilizando múltiples modelos entrenados y optimizados con datos reales.**

---

## 🧭 Índice

- [📌 Resumen del Proyecto](#-resumen-del-proyecto)  
- [📎 Enlaces Útiles](#-enlaces-útiles)  
- [🎯 Público Objetivo](#-público-objetivo)  
- [🧠 Arquitectura y Servicios](#-arquitectura-y-servicios)  
- [🚀 Futuras Implementaciones](#-futuras-implementaciones)  
- [🛠️ Herramientas y Tecnologías](#️-herramientas-y-tecnologías)  
- [📁 Estructura del Proyecto](#-estructura-del-proyecto)  
- [✍️ Instrucciones de Uso](#️-instrucciones-de-uso)  
- [👩‍💻 Contribuidores](#-contribuidores)   

---

## 📌 Resumen del Proyecto 

<p align="justify">  
Este proyecto implementa un sistema de <strong>clasificación</strong> que permite predecir la satisfacción de los clientes de las aerolineas. Hemos desarrollado y comparado múltiples modelos de machine learning, incluyendo Random Forest, Modelo KNN, Decission Tree y Naives Bayes optimizando sus parámetros para lograr el mejor rendimiento predictivo. El sistema está containerizado con Docker para garantizar la reproducibilidad y despliegue consistente en diferentes entornos.
</p>  

![screenshot](images/screenshot.png)


---

### ✨ Características  

| ✅ Puntos Fueltes | ❌ Limitaciones |
|----------------------------------------------------------|-----------------------------------------------------------------------|
| Múltiples modelos de ML entrenados y optimizados. | El rendimiento puede variar según la calidad y representatividad de los datos de entrada. |
| Arquitectura containerizada para fácil despliegue. | Requiere configuración inicial del entorno Docker. |
| Pipeline de preprocesamiento de datos robusto. | La escalabilidad puede verse limitada por recursos hardware. |
| Interfaz consistente y documentación completa. | Los modelos requieren reentrenamiento periódico para mantener precisión. |

---

## 📎 Enlaces Útiles

- [Repositorio en GitHub]([https://github.com/Factoria-F5-madrid/project-ai-clasificacion_G2]) 
- [Dataset Original]([https://drive.google.com/file/d/1oKFnhKBtO_-eEYenjplsVJAzbcAOYspq/view?pli=1])
- [Organización a través del método KanBan] ([https://github.com/orgs/Factoria-F5-madrid/projects/40])

---

## 🎯 Público Objetivo  

- **Científicos de datos** que buscan implementar sistemas de clasificación robustos.  
- **Desarrolladores** interesados en aplicaciones de machine learning containerizadas.  
- **Estudiantes** de ciencia de datos aprendiendo sobre comparación de modelos.  
- **Empresas** que necesitan soluciones predictivas escalables y reproducibles.  

---

## 🧠 Arquitectura y Servicios 


- **Preprocesamiento:** Pipeline de limpieza y transformación de datos
- **Modelado:** Múltiples algoritmos de clasificación (Naive Bayes, Random Forest, KNN y Decission Tree)
- **Containerización:** Docker para estandarización de entornos
- **Evaluación:** Métricas comprehensivas de rendimiento

---

## 🚀 Futuras Implementaciones 
 
- **Sistema de logging** comprehensivo para tracking de experimentos.  
- **Integración** con plataformas de MLops como MLflow.  

---

## 🛠️ Herramientas y Tecnologías  

### ⚙️ Backend y Modelo  

![Python](https://img.shields.io/badge/-Python-3776AB?logo=python&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/-Scikit--learn-F7931E?logo=scikit-learn&logoColor=white)
![Pandas](https://img.shields.io/badge/-Pandas-150458?logo=pandas&logoColor=white)
![Docker](https://img.shields.io/badge/-Docker-2496ED?logo=docker&logoColor=white)

### 📊 Análisis de Datos  

![Jupyter](https://img.shields.io/badge/-Jupyter-F37626?logo=jupyter&logoColor=white)
![NumPy](https://img.shields.io/badge/-NumPy-013243?logo=numpy&logoColor=white)
![Matplotlib](https://img.shields.io/badge/-Matplotlib-11557c?logo=matplotlib&logoColor=white)

### 🌐 Frontend  

![Streamlit](https://img.shields.io/badge/-Streamlit-a50050?logo=streamlit&logoColor=white)
![CSS3](https://img.shields.io/badge/-CSS3-a50050?logo=css3&logoColor=white)


---

## 📁 Estructura del Proyecto

```text
project-ai-clasificacion_G2/
├──  .vscode/
│   └── settings.json
├──  backend/
│   ├──  app/
│   │   ├── init.py
│   │   ├── config.py
│   │   ├── main.py
│   │   ├── model.py
│   │   ├── preprocessing.py
│   │   └── utils.py
│   └──  tests/
│       ├── conftest.py
│       ├── test_model.py
│       └── test_preprocessing.py
├──  data/
│   ├──  external/
│   │   ├── .gitkeep
│   │   └── ETL.ipynb
│   ├──  processed/
│   │   ├── .gitkeep
│   │   ├── Creator_data.py
│   │   ├── SQL_creator.py
│   │   ├── airline_passenger_satisfaction.db
│   │   └── airline_passenger_satisfaction_2.db
│   └──  raw/
│       ├── .gitkeep
│       └── airline_passenger_satisfaction.csv
├──  docs/
│   ├──  plots/
│   │   ├──  Decission_tree/
│   │   ├──  KN/ (11 archivos)
│   │   ├── cm_decision_tree_base.png
│   │   ├── cm_gradient_boosting_base.png
│   │   ├── cm_knn_base.png
│   │   ├── cm_logistic_regression_base.png
│   │   ├── cm_naive_bayes_base.png
│   │   ├── cm_random_forest_base.png
│   │   ├── cm_xgboost_base.png
│   │   ├── feature_importances_base.png
│   │   ├── model_comparison_auc.png
│   │   ├── roc_decision_tree_base.png
│   │   ├── roc_gradient_boosting_base.png
│   │   ├── roc_knn_base.png
│   │   ├── roc_logistic_regression_base.png
│   │   ├── roc_naive_bayes_base.png
│   │   ├── roc_random_forest_base.png
│   │   └── roc_xgboost_base.png
│   ├──  results/
│   │   ├── model_comparison.csv
│   │   └── model_comparison.md
│   ├── informe_tecnico.md
│   ├── presentacion_negocio.md
│   ├── presentacion_tecnica.md
│   └── trello_link.txt
├──  frontend/
│   ├──  modules/
│   │   ├── init.py
│   │   ├── dashboard.py
│   │   ├── data_loader.py
│   │   ├── models.py
│   │   └── utils.py
│   └── app.py
|
|
├──  images/
│   │    ├── logoempresasinfondo.png
│   │    ├── logoempresa.png
│   │   
├──  models/
│   ├──  Decission_tree/
│   ├──  KN/ (8 archivos .pkl)
│   ├── .gitkeep
│   ├── decision_tree_model_base.pkl
│   ├── gradient_boosting_model_base.pkl
│   ├── knn_model_base.pkl
│   ├── logistic_regression_model_base.pkl
│   ├── model_comparison_results_base.csv
│   ├── naive_bayes_model_base.pkl
│   ├── random_forest_model_base.pkl
│   └── xgboost_model_base.pkl
├──  notebooks/
│   ├── 01_EDA.ipynb
│   ├── 02_Modelo_Base.ipynb
│   ├── 03_Optimización.ipynb
│   ├── 04_Evaluación.ipynb
│   ├── 05_Export_Modelo.ipynb
│   ├── 06_ModeloKNN.ipynb
│   ├── 07_Decission_Tree.ipynb
│   ├── 08_Modelo_Naive_bayes.ipynb
│   └── 09_Modelo_XG_optimo.ipynb
├──  test/
│   ├── Descripciones de como funciona.md
│   ├── Seguridad.md
│   ├── pipeline_security.log
│   ├── test_security.py
│   └── verify_security.py
├── .dockerignore
├── .env
├── .env.example
├── .gitignore
├── Dockerfile
├── README.md
├── README_DOCKER.md
├── docker-compose.yml
├── docker-helper.sh
├── pipeline_security.log
├── requirements.txt
└── run_pipeline.py
```

## ✍️ Instrucciones de Uso

### 🧪 1. Clonar Repositorio 

```bash
git clone [URL-de-tu-repositorio]
cd project-ai-clasificacion_G2
```

### 🐳 2. Docker Compose (Recomendado)

Pipeline completo (ETL + API + UI):
```bash
docker-compose --profile full up --build
```

Solo API (requiere datos generados por ETL):
```bash
docker-compose --profile etl run --rm etl   # si aún no generaste la base de datos
docker-compose --profile api --profile etl up api
```

Solo UI:
```bash
docker-compose --profile ui up ui
```

Rebuild sin caché tras cambios en `requirements.txt`:
```bash
docker-compose build --no-cache
```

Verificar instalación de dependencias (por ejemplo, plotly):
```bash
docker-compose --profile api --profile etl run --rm api \
  python -c "import plotly,sys; print('plotly', plotly.__version__)"
```

### 📦 3. Instalación Manual (alternativa)

```bash
# Python 3.11 recomendado
pip install -r requirements.txt
python run_pipeline.py
```

---

## 👩‍💻 Contribuyentes

| Nombre | GitHub | LinkedIn |
|--------|--------|----------|
| **[José Andrés Lázaro]** | [![GitHub](https://img.shields.io/badge/GitHub-181717?logo=github&logoColor=white)]([https://github.com/Lazaroth93]) | [![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?logo=linkedin&logoColor=white)]([https://www.linkedin.com/in/andres-lazaro-/?originalSubdomain=es]) |
| **[Johi Ortiz Vallejos]** | [![GitHub](https://img.shields.io/badge/GitHub-181717?logo=github&logoColor=white)]([https://github.com/johiortiz]) | [![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?logo=linkedin&logoColor=white)]([https://www.linkedin.com/in/johi-ortiz-vallejos/]]) |
| **[Jabeich Andrés Benavides]** | [![GitHub](https://img.shields.io/badge/GitHub-181717?logo=github&logoColor=white)]([https://github.com/Jab-bee]) | [![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?logo=linkedin&logoColor=white)]([https://www.linkedin.com/in/jabeich-benavides/]) |
| **[Bunty Nanwani]** | [![GitHub](https://img.shields.io/badge/GitHub-181717?logo=github&logoColor=white)]([https://www.linkedin.com/in/buntynanwani/]) | [![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?logo=linkedin&logoColor=white)]([https://www.linkedin.com/in/buntynanwani/]) |
| **[Aroa Mateo Gómez]** | [![GitHub](https://img.shields.io/badge/GitHub-181717?logo=github&logoColor=white)]([https://github.com/Arowi95]) | [![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?logo=linkedin&logoColor=white)]([https://www.linkedin.com/in/aroamateogomez/]) |

---

**¿Preguntas o sugerencias?** ¡No dudes en abrir un *issue* en el repositorio!

---

<div align="center">

*Desarrollado con ❤️ usando Python y Scikit-learn*

</div>


