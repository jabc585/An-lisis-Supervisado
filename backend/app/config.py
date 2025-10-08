import os
from pathlib import Path
from typing import Final

class Settings:
    # Configuración básica
    APP_NAME: Final[str] = "Airline Satisfaction API"
    VERSION: Final[str] = "1.0.0"
    
    # Paths del proyecto
    BASE_DIR: Path = Path(__file__).parent.parent.parent
    DB_PATH: Path = BASE_DIR / "data" / "processed" / "airline_passenger_satisfaction.db"
    MODELS_DIR: Path = BASE_DIR / "models"
    # Rutas de modelos por defecto
    MODEL_LOGISTIC_PATH: Path = MODELS_DIR / "pipeline_logistic.pkl"
    MODEL_RF_PATH: Path = MODELS_DIR / "pipeline_randomforest.pkl"
    # Rutas de modelos básicos (sin pipeline)
    MODEL_BASIC_PATHS: dict[str, Path] = {
        "logistic_regression_base": MODELS_DIR / "modelo_logistic_regression_base.plk",
        "knn_base": MODELS_DIR / "modelo_knn_base.plk",
        "svm_base": MODELS_DIR / "modelo_svm_base.plk",
        "naive_bayes_base": MODELS_DIR / "modelo_naive_bayes_base.plk",
        "decision_tree_base": MODELS_DIR / "modelo_decision_tree_base.plk",
        "random_forest_base": MODELS_DIR / "modelo_random_forest_base.plk",
        "gbm_base": MODELS_DIR / "modelo_gbm_base.plk",
        "xgboost_base": MODELS_DIR / "modelo_xgboost_base.plk",
    }
    
    # Configuración del servidor
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    
    # Listas de features por defecto (vacías). Ajustar según el pipeline entrenado.
    NUMERIC_FEATURES: list[str] = []
    CATEGORICAL_FEATURES: list[str] = []
    RATING_FEATURES: list[str] = []
    ALL_FEATURES: list[str] = []
    
settings = Settings()