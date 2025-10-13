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
  
    # Rutas de modelos básicos (sin pipeline) — alineadas con los ficheros reales en models/*.pkl
    MODEL_BASIC_PATHS: dict[str, Path] = {
        "logistic_regression_base": MODELS_DIR / "logistic_regression_model_base.pkl",
        "knn_base": MODELS_DIR / "knn_model_base.pkl",
        "naive_bayes_base": MODELS_DIR / "naive_bayes_model_base.pkl",
        "decision_tree_base": MODELS_DIR / "decision_tree_model_base.pkl",
        "random_forest_base": MODELS_DIR / "random_forest_model_base.pkl",
        "gbm_base": MODELS_DIR / "gradient_boosting_model_base.pkl",
        "xgboost_base": MODELS_DIR / "xgboost_model_base.pkl",
    }
    
    # Configuración del servidor (propiedades dinámicas para reflejar variables de entorno actuales)
    @property
    def HOST(self) -> str:
        return os.getenv("HOST", "0.0.0.0")

    @property
    def PORT(self) -> int:
        try:
            return int(os.getenv("PORT", "8000"))
        except ValueError:
            # Si el valor de PORT es inválido, usar 8000 por defecto
            return 8000
    
    # Listas de features por defecto (vacías). Ajustar según el pipeline entrenado.
    NUMERIC_FEATURES: list[str] = []
    CATEGORICAL_FEATURES: list[str] = []
    RATING_FEATURES: list[str] = []
    ALL_FEATURES: list[str] = []
    
settings = Settings()