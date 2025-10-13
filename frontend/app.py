import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path
import sys
import logging
import hashlib
import os
from typing import Optional, Dict, Any
try:
    from streamlit_autorefresh import st_autorefresh
except (ImportError, ModuleNotFoundError):
    def st_autorefresh(*args, **kwargs):
        return None
from dotenv import load_dotenv

# Configuración inicial
load_dotenv()
ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT))

# Importaciones modulares
from modules.utils import validate_data as _validate_data
from modules.dashboard import show_dashboard as _show_dashboard
from modules.models import show_models as _show_models
from modules import radar_chart, violin_chart

# Configuración única
st.set_page_config(
    page_title="Airline Passenger Satisfaction",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Logging optimizado
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DataManager:
    """Gestor centralizado de datos con caching inteligente"""
    
    def __init__(self):
        self._cache = {}
        self.possible_db_paths = [
            ROOT / "data" / "processed" / "airline_passenger_satisfaction.db",
            Path("data") / "processed" / "airline_passenger_satisfaction.db",
            Path.cwd() / "data" / "processed" / "airline_passenger_satisfaction.db",
        ]
    
    def _find_database(self) -> Optional[Path]:
        """Encuentra la BD más reciente"""
        processed_dir = ROOT / "data" / "processed"
        if processed_dir.exists():
            candidates = list(processed_dir.glob("airline_passenger_satisfaction*.db"))
            if candidates:
                return max(candidates, key=lambda p: p.stat().st_mtime)
        
        # Fallback a rutas predefinidas
        for db_path in self.possible_db_paths:
            if db_path.exists():
                return db_path
        return None
    
    @st.cache_data(show_spinner="Cargando datos...", ttl=3600)
    def load_data(_self) -> Optional[pd.DataFrame]:
        """Carga datos con caching y manejo robusto de errores"""
        try:
            db_path = _self._find_database()
            if not db_path:
                st.error("❌ Base de datos no encontrada")
                return None
            
            with sqlite3.connect(str(db_path), timeout=10.0) as conn:
                # Validar estructura
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT name FROM sqlite_master 
                    WHERE type='table' AND name='airline_passenger_satisfaction'
                """)
                if not cursor.fetchone():
                    st.error("❌ Tabla principal no existe")
                    return None
                
                df = pd.read_sql_query("SELECT * FROM airline_passenger_satisfaction", conn)
            
            if df.empty:
                st.warning("⚠️ Tabla vacía")
                return None
            
            logger.info(f"✅ Datos cargados: {len(df)} registros")
            return df
            
        except Exception as e:
            logger.error(f"Error cargando datos: {e}")
            st.error(f"❌ Error: {str(e)}")
            return None
    
    @st.cache_data(show_spinner=False, ttl=300)
    def load_model_results(_self) -> Optional[pd.DataFrame]:
        """Carga resultados de modelos"""
        try:
            model_paths = [
                ROOT / "models" / "model_comparison_results_base.csv",
                Path("models") / "model_comparison_results_base.csv",
            ]
            
            for path in model_paths:
                if path.exists():
                    df = pd.read_csv(path)
                    required_cols = {"Models", "AUC", "Accuracy", "Precision", "Recall", "F1-Score"}
                    if required_cols.issubset(set(df.columns)):
                        return df
            
            st.warning("📊 Resultados de modelos no disponibles")
            return None
            
        except Exception as e:
            logger.error(f"Error cargando modelos: {e}")
            return None

class NavigationManager:
    """Gestor de navegación y estado de la aplicación"""
    
    def __init__(self):
        self.sections = {
            "Dashboard Principal": self.show_dashboard,
            "Modelos Base de ML": self.show_models,
            "Gráfico Radar": self.show_radar,
            "Gráfico Violín": self.show_violin,
        }
    
    def render_sidebar(self, data_manager: DataManager):
        """Renderiza sidebar con controles globales"""
        st.sidebar.image("../images/logo empresa.png", width=150)
        st.sidebar.title("✈️ Navegación")
        
        # Selección de sección principal
        app_mode = st.sidebar.selectbox("Selecciona una sección", list(self.sections.keys()))
        
        # Controles globales
        st.sidebar.markdown("---")
        st.sidebar.subheader("🔧 Controles Globales")
        
        auto_refresh = st.sidebar.checkbox("Autorefrescar cada 60s", value=False)
        if auto_refresh:
            st_autorefresh(interval=60_000, key="auto_refresh")
        
        if st.sidebar.button("🔄 Recargar datos", use_container_width=True):
            data_manager.load_data.clear()
            data_manager.load_model_results.clear()
            st.rerun()
        
        return app_mode
    
    def show_dashboard(self, data_manager: DataManager):
        """Muestra dashboard principal"""
        df = data_manager.load_data()
        if _validate_data(df):
            _show_dashboard(df)
        else:
            st.error("❌ Datos no válidos para el dashboard")
    
    def show_models(self, data_manager: DataManager):
        """Muestra módulo de modelos"""
        _show_models()
    
    def show_radar(self, data_manager: DataManager):
        """Muestra gráfico radar"""
        cmp_df = data_manager.load_model_results()
        if cmp_df is not None:
            radar_chart.render(cmp_df, key_prefix="radar_")
        else:
            st.error("❌ No hay datos de modelos para el gráfico radar")
    
    def show_violin(self, data_manager: DataManager):
        """Muestra gráfico violín"""
        cmp_df = data_manager.load_model_results()
        if cmp_df is not None:
            violin_chart.render(cmp_df, key_prefix="violin_")
        else:
            st.error("❌ No hay datos de modelos para el gráfico violín")

def main():
    """Aplicación principal optimizada"""
    # Inicialización
    data_manager = DataManager()
    nav_manager = NavigationManager()
    
    # Navegación
    selected_section = nav_manager.render_sidebar(data_manager)
    
    # Contenido principal
    if selected_section in nav_manager.sections:
        nav_manager.sections[selected_section](data_manager)

if __name__ == "__main__":
    main()