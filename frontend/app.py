import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path
import sys
import logging
from typing import Optional
from streamlit_autorefresh import st_autorefresh

# Asegurar que 'frontend/modules' esté importable
sys.path.append(str(Path(__file__).resolve().parent))

from modules.utils import validate_data as _validate_data
from modules.dashboard import show_dashboard as _show_dashboard
from modules.models import show_models as _show_models
from modules import radar_chart, violin_chart

# Configuración única de página
st.set_page_config(
    page_title="Airline Passenger Satisfaction",
    page_icon="✈️",
    layout="wide"
)

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@st.cache_data(show_spinner=False, ttl=3600)
def load_data() -> Optional[pd.DataFrame]:
    """
    Carga de datos robusta manteniendo la lógica en app.
    Busca la base en rutas comunes para funcionar en local y Docker.
    """
    try:
        possible_paths = [
            Path("data/processed/airline_passenger_satisfaction.db"),
            Path(__file__).parents[1] / "data" / "processed" / "airline_passenger_satisfaction.db",
            Path(__file__).parents[2] / "data" / "processed" / "airline_passenger_satisfaction.db",
            Path.cwd() / "data" / "processed" / "airline_passenger_satisfaction.db",
        ]

        db_path = next((p for p in possible_paths if p.exists()), None)
        if db_path is None:
            st.error("❌ Base de datos no encontrada en las ubicaciones esperadas")
            st.info("Se intentaron las siguientes rutas:")
            for p in possible_paths:
                st.write(f"- {p} (Existe: {p.exists()})")
            return None

        conn = sqlite3.connect(str(db_path))
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='airline_passenger_satisfaction'")
            if not cursor.fetchone():
                st.error("❌ La tabla 'airline_passenger_satisfaction' no existe en la base de datos")
                return None

            df = pd.read_sql_query("SELECT * FROM airline_passenger_satisfaction", conn)
        finally:
            conn.close()

        if df.empty:
            st.warning("⚠️ La tabla no contiene datos")
            return None

        logger.info(f"Datos cargados: {len(df)} registros")
        return df

    except sqlite3.Error as e:
        st.error(f"❌ Error de base de datos: {str(e)}")
        logger.error(f"Database error: {str(e)}")
        return None
    except Exception as e:
        st.error(f"❌ Error inesperado al cargar datos: {str(e)}")
        logger.error(f"Unexpected error loading data: {str(e)}")
        return None


def validate_data(df: Optional[pd.DataFrame]) -> bool:
    """Valida datos usando la función del módulo utils"""
    return _validate_data(df)


def show_dashboard(df: pd.DataFrame):
    """Llama al dashboard del módulo correspondiente"""
    _show_dashboard(df)


def show_models():
    """Llama al módulo de modelos"""
    _show_models()


# Carga CSV de comparación de modelos para Radar/Violín
REQUIRED_MODEL_COLS = {"Models", "AUC", "Accuracy", "Precision", "Recall", "F1-Score"}

@st.cache_data(show_spinner=False, ttl=60)
def _load_models_csv(path: str = "models/model_comparison_results_base.csv") -> Optional[pd.DataFrame]:
    try:
        try:
            df = pd.read_csv(path)
        except Exception:
            df = pd.read_csv(path, sep=";")
    except Exception as e:
        st.error(f"❌ No se pudo leer el CSV de modelos en {path}: {e}")
        return None
    
    missing = REQUIRED_MODEL_COLS.difference(set(df.columns))
    if missing:
        st.error("❌ El CSV de modelos debe contener las columnas: " + ", ".join(sorted(REQUIRED_MODEL_COLS)))
        st.info("Faltan: " + ", ".join(sorted(missing)))
        return None
    
    return df

def main():
    """Aplicación principal que controla la navegación y módulos"""
    # Título principal
    #st.title("✈️ Airline Passenger Satisfaction Analysis")

    # Sidebar para navegación
    st.sidebar.image("https://cdn-icons-png.flaticon.com/512/829/829445.png", width=80)
    st.sidebar.title("Navegación")
    app_mode = st.sidebar.selectbox(
        "Selecciona una sección",
        ["Dashboard Principal", "Modelos Base de ML"]
    )
    
    # Controles globales: autorefresco y recarga
    auto_refresh = st.sidebar.checkbox("Autorefrescar cada 60s", value=False, help="Vuelve a ejecutar la app automáticamente")
    if auto_refresh:
        st_autorefresh(interval=60_000, key="auto_refresh")

    col1, col2 = st.sidebar.columns(2)
    if col1.button("Recargar datos", help="Limpia caché y recarga"):
        load_data.clear()
        _load_models_csv.clear()
        st.rerun()
        
    # Flujo por sección
    if app_mode in ["Dashboard Principal", "Modelos Base de ML"]:
        # Cargar y validar datos de la base SQLite
        df = load_data()
        if not validate_data(df):
            st.error("❌ No se pudieron cargar los datos necesarios. Verifica la base de datos.")
            return

        if app_mode == "Dashboard Principal":
            show_dashboard(df)
        elif app_mode == "Modelos Base de ML":
            show_models()

    elif app_mode == "Gráfico Radar":
        cmp_df = _load_models_csv()
        if cmp_df is None:
            return
        radar_chart.render(cmp_df, key_prefix="radar_")

    elif app_mode == "Gráfico Violín":
        cmp_df = _load_models_csv()
        if cmp_df is None:
            return
        violin_chart.render(cmp_df, key_prefix="violin_")

    # Cargar datos una sola vez de forma segura
    df = load_data()

    # Validar datos antes de proceder
    if not validate_data(df):
        st.error("❌ No se pudieron cargar los datos necesarios. Verifica la base de datos.")
        return

    # Navegación entre módulos
    if app_mode == "Dashboard Principal":
        show_dashboard(df)
    elif app_mode == "Modelos Base de ML":
        show_models()


if __name__ == "__main__":
    main()