import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from .config import settings

class DataPreprocessor:
    def __init__(self):
        self.feature_names = settings.ALL_FEATURES
    
    def preprocess_for_model(self, model, input_data: Dict[str, Any]) -> pd.DataFrame:
        """Preprocesa una única fila de entrada para el modelo dado.

        - Usa model.feature_names_in_ si está disponible para ordenar/seleccionar columnas.
        - Convierte a numérico y rellena valores faltantes con la mediana (o 0 si no hay mediana).
        """
        # A DataFrame de una fila
        df = pd.DataFrame([input_data])

        # Determinar columnas esperadas
        if hasattr(model, "feature_names_in_") and getattr(model, "feature_names_in_", None) is not None:
            expected = list(model.feature_names_in_)
        elif self.feature_names:
            expected = list(self.feature_names)
        else:
            # fallback: usa columnas numéricas presentes
            expected = list(df.select_dtypes(include=[np.number]).columns)

        # Asegurar todas las columnas esperadas
        for col in expected:
            if col not in df.columns:
                df[col] = pd.NA

        # Seleccionar y ordenar
        df = df[expected]

        # Coaccionar a numérico
        for c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")

        # Relleno con mediana
        for c in df.columns:
            if df[c].isna().any():
                med = df[c].median()
                if pd.isna(med):
                    med = 0.0
                df[c] = df[c].fillna(med)

        return df
    
    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Limpiar datos"""
        # Copiar el DataFrame para evitar warnings
        df_clean = df.copy()
        
        # Convertir columnas categóricas si es necesario
        categorical_cols = settings.CATEGORICAL_FEATURES
        for col in categorical_cols:
            if col in df_clean.columns:
                df_clean[col] = df_clean[col].astype(str)
        
        return df_clean
    
    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Manejar valores faltantes"""
        df_filled = df.copy()
        
        # Para variables numéricas, llenar con mediana
        numeric_cols = settings.NUMERIC_FEATURES
        for col in numeric_cols:
            if col in df_filled.columns and df_filled[col].isna().any():
                df_filled[col] = df_filled[col].fillna(df_filled[col].median())
        
        # Para variables categóricas, llenar con moda
        categorical_cols = settings.CATEGORICAL_FEATURES
        for col in categorical_cols:
            if col in df_filled.columns and df_filled[col].isna().any():
                df_filled[col] = df_filled[col].fillna(df_filled[col].mode()[0] if not df_filled[col].mode().empty else "Unknown")
        
        # Para variables de rating, llenar con 3 (neutral)
        rating_cols = settings.RATING_FEATURES
        for col in rating_cols:
            if col in df_filled.columns and df_filled[col].isna().any():
                df_filled[col] = df_filled[col].fillna(3)
        
        return df_filled

# Instancia global del preprocesador
preprocessor = DataPreprocessor()