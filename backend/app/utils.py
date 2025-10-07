import pickle
from pathlib import Path
from typing import Any, Dict, Optional
import pandas as pd
from .config import settings

def load_model(model_path: Path):
    """Cargar modelo desde archivo pickle"""
    try:
        with open(model_path, 'rb') as file:
            return pickle.load(file)
    except Exception as e:
        raise Exception(f"Error loading model from {model_path}: {str(e)}")

def save_model(model, model_path: Path):
    """Guardar modelo en archivo pickle"""
    try:
        with open(model_path, 'wb') as file:
            pickle.dump(model, file)
    except Exception as e:
        raise Exception(f"Error saving model to {model_path}: {str(e)}")

def validate_input_data(data: Dict[str, Any], model: Optional[Any] = None) -> bool:
    """Validar datos de entrada para predicción.
    Si el modelo tiene feature_names_in_, verifica que al menos una clave coincida.
    Si no hay referencia, acepta el payload para que el preprocesador intente alinearlo.
    """
    expected = []
    if model is not None and hasattr(model, "feature_names_in_") and getattr(model, "feature_names_in_", None) is not None:
        expected = list(model.feature_names_in_)
    elif getattr(settings, "ALL_FEATURES", None):
        expected = list(settings.ALL_FEATURES)

    if not expected:
        return True

    # Requerimos al menos una coincidencia
    return any(k in expected for k in data.keys())

def format_prediction(predicted, probabilities) -> Dict[str, Any]:
    """Formatear respuesta de predicción"""
    return {
        "prediction": int(predicted),
        "probabilities": probabilities,
    }

def get_db_data(limit: int = None) -> pd.DataFrame:
    """Obtener datos de la base de datos SQLite"""
    import sqlite3
    conn = sqlite3.connect(settings.DB_PATH)
    try:
        query = "SELECT * FROM airline_passenger_satisfaction"
        if limit:
            query += f" LIMIT {limit}"
        df = pd.read_sql_query(query, conn)
        return df
    finally:
        conn.close()