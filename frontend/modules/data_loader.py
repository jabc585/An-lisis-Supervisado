import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path
import logging
from typing import Optional

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@st.cache_data(show_spinner=False, ttl=3600)
def load_data() -> Optional[pd.DataFrame]:
    """
    Carga datos de forma segura desde SQLite con manejo robusto de errores
    """
    try:
        # Rutas relativas desde el directorio del proyecto
        possible_paths = [
            Path("data/processed/airline_passenger_satisfaction.db"),
            Path(__file__).parents[1] / "data" / "processed" / "airline_passenger_satisfaction.db",
            Path(__file__).parents[2] / "data" / "processed" / "airline_passenger_satisfaction.db",
            Path.cwd() / "data" / "processed" / "airline_passenger_satisfaction.db",
        ]
        
        db_path = None
        for path in possible_paths:
            if path.exists():
                db_path = path
                st.success(f"✅ Base de datos encontrada en: {db_path}")
                break
        
        if db_path is None:
            st.error("❌ Base de datos no encontrada en las ubicaciones esperadas")
            # Mostrar las rutas que se intentaron
            st.info("Se intentaron las siguientes rutas:")
            for path in possible_paths:
                st.write(f"- {path} (Existe: {path.exists()})")
            return None
            
        # Conexión segura
        conn = sqlite3.connect(str(db_path))
        
        # Validar que la tabla existe
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='airline_passenger_satisfaction'")
        if not cursor.fetchone():
            st.error("❌ La tabla 'airline_passenger_satisfaction' no existe en la base de datos")
            conn.close()
            return None
            
        # Cargar datos con validación
        query = "SELECT * FROM airline_passenger_satisfaction"
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        # Validaciones básicas del DataFrame
        if df.empty:
            st.warning("⚠️ La tabla no contiene datos")
            return None
            
        logger.info(f"Datos cargados exitosamente: {len(df)} registros")
        return df
        
    except sqlite3.Error as e:
        st.error(f"❌ Error de base de datos: {str(e)}")
        logger.error(f"Database error: {str(e)}")
        return None
    except Exception as e:
        st.error(f"❌ Error inesperado al cargar datos: {str(e)}")
        logger.error(f"Unexpected error loading data: {str(e)}")
        return None

@st.cache_data(show_spinner=False, ttl=3600)
def load_model_results() -> Optional[pd.DataFrame]:
    """
    Carga resultados de modelos de forma segura
    """
    try:
        # Rutas relativas desde el directorio del proyecto
        possible_paths = [
            Path("models/model_comparison_results_base.csv"),
            Path(__file__).parents[1] / "models" / "model_comparison_results_base.csv",
            Path(__file__).parents[2] / "models" / "model_comparison_results_base.csv",
            Path.cwd() / "models" / "model_comparison_results_base.csv",
        ]
        
        results_path = None
        for path in possible_paths:
            if path.exists():
                results_path = path
                break
        
        if not results_path:
            st.warning("📊 Resultados de modelos no disponibles aún")
            return None
            
        results_df = pd.read_csv(results_path)
        
        # Validar estructura esperada
        required_columns = ['Model', 'Accuracy', 'AUC', 'F1-Score']
        if not all(col in results_df.columns for col in required_columns):
            st.error("❌ Formato de resultados de modelos incorrecto")
            return None
            
        return results_df
        
    except Exception as e:
        st.error(f"❌ Error cargando resultados de modelos: {str(e)}")
        logger.error(f"Error loading model results: {str(e)}")
        return None

def get_plot_path(plot_name: str) -> Optional[Path]:
    """
    Encuentra la ruta correcta para los archivos de gráficos
    """
    possible_paths = [
        Path(f"docs/plots/{plot_name}"),
        Path(__file__).parents[1] / "docs" / "plots" / plot_name,
        Path(__file__).parents[2] / "docs" / "plots" / plot_name,
        Path.cwd() / "docs" / "plots" / plot_name,
    ]
    
    for path in possible_paths:
        if path.exists():
            return path
    return None

def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Preprocesamiento seguro y robusto de datos
    """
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
            
            available_rating_cols = [col for col in rating_columns if col in df_processed.columns]
            
            if available_rating_cols:
                # Calcular promedio solo de columnas numéricas válidas
                numeric_data = df_processed[available_rating_cols].apply(pd.to_numeric, errors='coerce')
                df_processed['Overall_Rating'] = numeric_data.mean(axis=1)
        
        # Normalizar columna de satisfacción
        if 'Satisfaction' in df_processed.columns:
            df_processed['Satisfaction'] = df_processed['Satisfaction'].astype(str).str.lower()
        
        return df_processed
        
    except Exception as e:
        logger.error(f"Error en preprocesamiento: {str(e)}")
        return df  # Retornar datos originales en caso de error