"""
Modelo de satisfacción
"""

import pandas as pd
from typing import Dict, Any, List
import numpy as np
from .config import settings
from .utils import load_model
from .preprocessing import preprocessor


class SatisfactionModel:
    def __init__(self):
        self.loaded_models: dict[str, Any] = {}
        self.current_model: str | None = None

    def load_model(self, model_name: str = "logistic_regression_base") -> bool:
        """Cargar un modelo.
        Soporta modelos básicos (.plk) definidos en settings.MODEL_BASIC_PATHS y legacy (pipeline_*).
        """
        model_paths = {
            **getattr(settings, "MODEL_BASIC_PATHS", {}),
            "logistic": getattr(settings, "MODEL_LOGISTIC_PATH", None),
            "random_forest": getattr(settings, "MODEL_RF_PATH", None),
        }

        if model_name not in model_paths or model_paths[model_name] is None:
            raise ValueError(f"Modelo {model_name} no disponible. Opciones: {list(k for k,v in model_paths.items() if v)}")

        try:
            model = load_model(model_paths[model_name])
            self.loaded_models[model_name] = model
            self.current_model = model_name
            return True
        except Exception as e:
            print(f"Error cargando modelo {model_name}: {e}")
            return False

    def _get_active_model(self):
        if not self.current_model or self.current_model not in self.loaded_models:
            raise RuntimeError("No hay modelo activo. Cargue uno con load_model().")
        return self.loaded_models[self.current_model]

    def predict(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Realiza predicción con el modelo activo."""
        model = self._get_active_model()

        # Preprocesar y alinear columnas
        X = preprocessor.preprocess_for_model(model, input_data)

        # Predicción y probas
        y_hat = model.predict(X)[0]
        if hasattr(model, "predict_proba"):
            proba = model.predict_proba(X)[0].tolist()
        else:
            proba = [1 - int(y_hat), int(y_hat)] if y_hat in [0, 1] else [0.5, 0.5]

        return {
            "prediction": int(y_hat),
            "probabilities": proba,
            "prediction_label": "satisfied" if int(y_hat) == 1 else "neutral or dissatisfied",
            "model_used": self.current_model,
        }

    def batch_predict(self, data_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        for row in data_list:
            try:
                results.append(self.predict(row))
            except Exception as e:
                results.append({"error": str(e), "input_data": row})
        return results

    def get_model_info(self) -> Dict[str, Any]:
        available = [k for k, v in {
            **getattr(settings, "MODEL_BASIC_PATHS", {}),
            "logistic": getattr(settings, "MODEL_LOGISTIC_PATH", None),
            "random_forest": getattr(settings, "MODEL_RF_PATH", None),
        }.items() if v]
        active = self.loaded_models.get(self.current_model)
        features = list(getattr(active, "feature_names_in_", [])) if active is not None else []
        return {
            "loaded_models": list(self.loaded_models.keys()),
            "current_model": self.current_model,
            "available_models": available,
            "feature_names": features,
        }


# Instancia global del modelo
satisfaction_model = SatisfactionModel()