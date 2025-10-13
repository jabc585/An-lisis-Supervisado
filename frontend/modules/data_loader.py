import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path
import logging
from typing import Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Definir base del proyecto una sola vez
PROJECT_ROOT = Path(__file__).parents[2]  # Desde frontend/modules/ sube 2 niveles

@st.cache_data(show_spinner=False, ttl=3600)
def load_data() -> Optional[pd.DataFrame]:
    """Carga datos de forma segura desde SQLite"""
    try:
        # Ruta optimizada y simplificada
        db_path = PROJECT_ROOT / "data" / "processed" / "airline_passenger_satisfaction.db"
        
        if not db_path.exists():
            st.error(f"❌ Base de datos no encontrada en: {db_path}")
            # Fallback para desarrollo local
            db_path = Path.cwd() / "data" / "processed" / "airline_passenger_satisfaction.db"
            if not db_path.exists():
                st.info("💡 Tip: Verifica que la base de datos esté en data/processed/")
                return None
        
        # Conexión y validación
        with sqlite3.connect(str(db_path)) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='airline_passenger_satisfaction'")
            
            if not cursor.fetchone():
                st.error("❌ Tabla 'airline_passenger_satisfaction' no existe")
                return None
            
            df = pd.read_sql_query("SELECT * FROM airline_passenger_satisfaction", conn)
        
        if df.empty:
            st.warning("⚠️ La tabla no contiene datos")
            return None
        
        logger.info(f"✅ Datos cargados: {len(df)} registros desde {db_path}")
        return df
        
    except sqlite3.Error as e:
        st.error(f"❌ Error de base de datos: {str(e)}")
        logger.error(f"Database error: {str(e)}")
        return None
    except Exception as e:
        st.error(f"❌ Error inesperado: {str(e)}")
        logger.error(f"Unexpected error: {str(e)}")
        return None


@st.cache_data(show_spinner=False, ttl=3600)
def load_model_results() -> Optional[pd.DataFrame]:
    """Carga resultados de modelos"""
    try:
        results_path = PROJECT_ROOT / "models" / "model_comparison_results_base.csv"
        
        if not results_path.exists():
            # Fallback
            results_path = Path.cwd() / "models" / "model_comparison_results_base.csv"
            if not results_path.exists():
                st.warning("📊 Resultados de modelos no disponibles aún")
                return None
        
        results_df = pd.read_csv(results_path)
        
        # Validar estructura
        required_columns = ['Model', 'Accuracy', 'AUC', 'F1-Score']
        if not all(col in results_df.columns for col in required_columns):
            st.error("❌ Formato de resultados incorrecto")
            return None
        
        logger.info(f"✅ Resultados cargados desde {results_path}")
        return results_df
        
    except Exception as e:
        st.error(f"❌ Error cargando resultados: {str(e)}")
        logger.error(f"Error loading model results: {str(e)}")
        return None


def get_plot_path(plot_name: str) -> Optional[Path]:
    """Encuentra ruta para archivos de gráficos"""
    plot_path = PROJECT_ROOT / "docs" / "plots" / plot_name
    
    if plot_path.exists():
        return plot_path
    
    # Fallback
    plot_path = Path.cwd() / "docs" / "plots" / plot_name
    return plot_path if plot_path.exists() else None


def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    """Preprocesamiento seguro y robusto de datos"""
    try:
        df_processed = df.copy()
        
        # Normalizar nombres de columnas
        column_mapping = {
            'Departure_Delay': 'Departure_Delay_in_Minutes',
            'Arrival_Delay': 'Arrival_Delay_in_Minutes'
        }
        
        for old_col, new_col in column_mapping.items():
            if old_col in df_processed.columns and new_col not in df_processed.columns:
                df_processed[new_col] = df_processed[old_col]
        
        # Calcular Overall_Rating si no existe
        if 'Overall_Rating' not in df_processed.columns:
            rating_columns = [
                'Inflight_wifi_service', 'Departure_Arrival_time_convenient',
                'Ease_of_Online_booking', 'Gate_location', 'Food_and_drink',
                'Online_boarding', 'Seat_comfort', 'Inflight_entertainment',
                'On_board_service', 'Leg_room_service', 'Baggage_handling',
                'Checkin_service', 'Inflight_service',
            ]
            
            available_cols = [col for col in rating_columns if col in df_processed.columns]
            
            if available_cols:
                numeric_data = df_processed[available_cols].apply(pd.to_numeric, errors='coerce')
                df_processed['Overall_Rating'] = numeric_data.mean(axis=1)
        
        # Normalizar satisfacción
        if 'Satisfaction' in df_processed.columns:
            df_processed['Satisfaction'] = df_processed['Satisfaction'].astype(str).str.lower()
        
        return df_processed
        
    except Exception as e:
        logger.error(f"Error en preprocesamiento: {str(e)}")
        return df