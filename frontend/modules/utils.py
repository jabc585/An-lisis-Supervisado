import streamlit as st
import pandas as pd
from typing import Optional

def setup_page():
    """
    Configuración segura de la página
    """
    st.set_page_config(
        page_title="Airline Passenger Satisfaction",
        page_icon="✈️",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # CSS personalizado para mejor seguridad y estilo
    st.markdown("""
    <style>
    .main .block-container {
        padding-top: 2rem;
    }
    .stAlert {
        border-left: 4px solid #ff4b4b;
    }
    .stWarning {
        border-left: 4px solid #f0ad4e;
    }
    </style>
    """, unsafe_allow_html=True)

def validate_data(df: Optional[pd.DataFrame]) -> bool:
    """
    Valida que los datos sean adecuados para el análisis
    """
    if df is None:
        return False
    
    if df.empty:
        st.warning("⚠️ El dataset está vacío")
        return False
    
    # Verificar columnas mínimas requeridas
    required_columns = ['Satisfaction', 'Type_of_Travel', 'Class']
    missing_columns = [col for col in required_columns if col not in df.columns]
    
    if missing_columns:
        st.warning(f"⚠️ Faltan columnas requeridas: {', '.join(missing_columns)}")
        return False
    
    return True

def safe_metric_calculation(func):
    """
    Decorator para cálculos seguros de métricas
    """
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            st.error(f"Error en cálculo de métrica: {str(e)}")
            return None
    return wrapper