import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path
import sys
import logging
from typing import Optional
from dotenv import load_dotenv
import subprocess

try:
    from streamlit_autorefresh import st_autorefresh
except (ImportError, ModuleNotFoundError):
    def st_autorefresh(*args, **kwargs):
        return None

# Configuración de rutas dinámicas (rutas flotantes)
FRONTEND_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = FRONTEND_ROOT.parent
DATA_DIR = PROJECT_ROOT / "data" / "processed"
MODELS_DIR = PROJECT_ROOT / "models"
IMAGES_DIR = PROJECT_ROOT / "images"
PLOTS_DIR = PROJECT_ROOT / "docs" / "plots"

# Añadir frontend al path
sys.path.insert(0, str(FRONTEND_ROOT))

# Cargar variables de entorno
load_dotenv(PROJECT_ROOT / ".env")

# Importaciones modulares
try:
    from modules.utils import validate_data as _validate_data
    from modules.dashboard import show_dashboard as _show_dashboard
    from modules.models import show_models as _show_models
    from modules import radar_chart, violin_chart
except ImportError as e:
    st.error(f"Error importando módulos: {e}")
    # Importaciones alternativas para desarrollo
    import importlib.util
    import os
    
    # Añadir el directorio modules al path
    modules_dir = FRONTEND_ROOT / "modules"
    sys.path.insert(0, str(modules_dir))
    
    from utils import validate_data as _validate_data
    from dashboard import show_dashboard as _show_dashboard
    from models import show_models as _show_models
    import radar_chart, violin_chart

# Configuración de página
st.set_page_config(
    page_title="Airline Passenger Satisfaction",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Logging optimizado
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(PROJECT_ROOT / "app.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class DataManager:
    """Gestor centralizado de datos con rutas optimizadas"""
    
    def __init__(self, db_filename: str = "airline_passenger_satisfaction.db"):
        self._cache = {}
        self.db_filename = db_filename
        self.db_path = DATA_DIR / db_filename
        self.model_results_path = MODELS_DIR / "model_comparison_results_base.csv"
    
    def _find_database(self) -> Optional[Path]:
        """Encuentra la base de datos con fallback inteligente"""
        # Prioridad 1: Ruta principal
        if self.db_path.exists():
            logger.info(f"Base de datos encontrada: {self.db_path}")
            return self.db_path
        
        # Prioridad 2: Buscar en directorio processed
        if DATA_DIR.exists():
            db_files = list(DATA_DIR.glob("*.db"))
            if db_files:
                latest_db = max(db_files, key=lambda p: p.stat().st_mtime)
                logger.info(f"Base de datos alternativa encontrada: {latest_db}")
                return latest_db
        
        logger.error("No se encontró ninguna base de datos")
        return None
    
    @st.cache_data(show_spinner="🔄 Cargando datos...", ttl=3600)
    def load_data(_self, cache_key: str) -> Optional[pd.DataFrame]:
        """Carga datos desde SQLite con validación robusta"""
        try:
            db_path = _self._find_database()
            if not db_path:
                st.error("❌ Base de datos no encontrada en:")
                # Evitar mostrar ruta absoluta en UI
                try:
                    st.code(str(DATA_DIR.relative_to(PROJECT_ROOT)))
                except Exception:
                    st.code("data/processed/")
                st.info("💡 Asegúrate de que el archivo airline_passenger_satisfaction.db existe")
                return None
            
            # Conexión a la base de datos
            with sqlite3.connect(str(db_path), timeout=10.0) as conn:
                # Validar tabla
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT name FROM sqlite_master 
                    WHERE type='table'
                """)
                tables = cursor.fetchall()
                table_names = [table[0] for table in tables]
                
                st.info(f"📋 Tablas disponibles: {', '.join(table_names)}")
                
                # Usar la primera tabla disponible
                if not table_names:
                    st.error("❌ No hay tablas en la base de datos")
                    return None
                
                table_name = table_names[0]  # Usar la primera tabla
                if 'airline_passenger_satisfaction' in table_names:
                    table_name = 'airline_passenger_satisfaction'
                
                # Cargar datos
                df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
            
            if df.empty:
                st.warning("⚠️ La tabla está vacía")
                return None
            
            logger.info(f"✅ Datos cargados exitosamente: {len(df):,} registros, {len(df.columns)} columnas")
            
            # Preprocesamiento básico
            df = _self._preprocess_data(df)
            return df
            
        except sqlite3.Error as e:
            logger.error(f"Error de SQLite: {e}")
            st.error(f"❌ Error de base de datos: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Error inesperado: {e}")
            st.error(f"❌ Error crítico: {str(e)}")
            return None
    
    def _preprocess_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Preprocesamiento básico de datos"""
        df_processed = df.copy()
        
        # Normalización de nombres de columnas
        column_aliases = {
            'Departure_Delay': 'Departure_Delay_in_Minutes',
            'Arrival_Delay': 'Arrival_Delay_in_Minutes',
            'satisfaction': 'Satisfaction'
        }
        
        for alias, standard in column_aliases.items():
            if alias in df_processed.columns and standard not in df_processed.columns:
                df_processed[standard] = df_processed[alias]
        
        return df_processed
    
    @st.cache_data(show_spinner=False, ttl=300)
    def load_model_results(_self) -> Optional[pd.DataFrame]:
        """Carga resultados de modelos desde CSV"""
        try:
            if not _self.model_results_path.exists():
                logger.warning(f"Archivo de modelos no encontrado: {_self.model_results_path}")
                st.warning(f"⚠️ Archivo de modelos no encontrado: {_self.model_results_path.name}")
                return None
            
            df = pd.read_csv(_self.model_results_path)
            
            if df.empty:
                st.warning("⚠️ El archivo de modelos está vacío")
                return None
            
            logger.info(f"✅ Resultados de modelos cargados: {len(df)} modelos")
            return df
            
        except Exception as e:
            logger.error(f"Error cargando resultados de modelos: {e}")
            st.error(f"❌ Error cargando modelos: {str(e)}")
            return None


class NavigationManager:
    """Gestor de navegación con rutas optimizadas"""
    
    def __init__(self):
        self.logo_path = IMAGES_DIR / "logo empresa.png"
        self.sections = {
            "🏠 Dashboard Principal": self.show_dashboard,
            "🧪 Dashboard BD2": self.show_dashboard_db2,
            "🤖 Modelos Base de ML": self.show_models,
            "📊 Gráfico Radar": self.show_radar,
            "🎻 Gráfico Violín": self.show_violin,
        }
    
    def render_sidebar(self, data_manager: DataManager):
        """Renderiza sidebar con logo y controles"""
        # Logo con fallback
        if self.logo_path.exists():
            st.sidebar.image(str(self.logo_path), width=150)
        else:
            # Intentar con el logo sin fondo
            alt_logo_path = IMAGES_DIR / "Logo empresa sin fondo.png"
            if alt_logo_path.exists():
                st.sidebar.image(str(alt_logo_path), width=150)
            else:
                st.sidebar.title("✈️ Airline Analytics")
        
        st.sidebar.title("🧭 Navegación")
        
        # Selección de sección
        app_mode = st.sidebar.selectbox(
            "Selecciona una sección",
            list(self.sections.keys()),
            key="nav_section"
        )
        
        # Controles globales
        st.sidebar.markdown("---")
        st.sidebar.subheader("🔧 Controles Globales")
        
        # Autorefresh
        auto_refresh = st.sidebar.checkbox(
            "🔄 Autorefrescar cada 60s", 
            value=False,
            help="Actualiza automáticamente los datos cada minuto"
        )
        if auto_refresh:
            st_autorefresh(interval=60_000, key="auto_refresh")
        
        # Botón de recarga manual
        if st.sidebar.button("🔄 Recargar datos", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
        
        # Info de rutas (expandible)
        with st.sidebar.expander("📁 Información del Sistema"):
            st.caption(f"**Proyecto:** {PROJECT_ROOT.name}")
            st.caption(f"**Base de datos:** {data_manager.db_path.name if data_manager.db_path.exists() else '❌ No encontrada'}")
            st.caption(f"**Modelos cargados:** {'✅ Sí' if data_manager.model_results_path.exists() else '❌ No'}")
            # Mostrar ruta relativa para no exponer paths absolutos
            try:
                st.caption(f"**Directorio datos:** {DATA_DIR.relative_to(PROJECT_ROOT)}")
            except Exception:
                st.caption("**Directorio datos:** data/processed/")
        
        return app_mode
    
    def show_dashboard(self, data_manager: DataManager):
        """Muestra dashboard principal"""
        df = data_manager.load_data(cache_key=str(data_manager.db_path))
        if df is not None and not df.empty:
            _show_dashboard(df)
        else:
            st.error("❌ No se pudieron cargar los datos para el dashboard")
            st.info("💡 Verifica que la base de datos exista y contenga datos")
    
    def show_dashboard_db2(self, _data_manager: DataManager):
        """Dashboard alterno usando airline_passenger_satisfaction_2.db con botón de generación"""
        # Usar DataManager apuntando a la segunda base de datos
        dm2 = DataManager(db_filename="airline_passenger_satisfaction_2.db")

        st.subheader("🧪 Dashboard Alterno (DB: airline_passenger_satisfaction_2.db)")

        colA, colB = st.columns([1, 2])
        with colA:
            if st.button("⚙️ Generar base de datos (50k)", use_container_width=True, help="Ejecuta Creator_data.py para generar y anexar 50k filas"):
                try:
                    script_path = PROJECT_ROOT / "data" / "processed" / "Creator_data.py"
                    if not script_path.exists():
                        st.error(f"❌ Script no encontrado: {script_path}")
                    else:
                        with st.spinner("Generando datos... esto puede tardar unos minutos"):
                            result = subprocess.run(
                                [sys.executable, str(script_path)],
                                cwd=str(PROJECT_ROOT),
                                capture_output=True,
                                text=True,
                                check=False,
                            )
                        if result.returncode == 0:
                            st.success("✅ Generación completada")
                            with st.expander("📄 Salida del generador", expanded=False):
                                st.code(result.stdout or "(sin salida)")
                            # Refrescar cachés y recargar
                            st.cache_data.clear()
                            st.rerun()
                        else:
                            st.error("❌ Falló la generación de datos")
                            with st.expander("⚠️ Detalles del error", expanded=True):
                                st.code(result.stdout + "\n" + result.stderr)
                except Exception as e:
                    st.error(f"❌ Error ejecutando generador: {e}")
        with colB:
            # Mostrar ruta relativa para no exponer path absoluto
            try:
                rel_db2 = dm2.db_path.relative_to(PROJECT_ROOT)
                st.info(f"📁 Fuente: {rel_db2}")
            except Exception:
                st.info(f"📁 Fuente: {dm2.db_path.name}")

        # Cargar y mostrar dashboard con la BD2
        df2 = dm2.load_data(cache_key=str(dm2.db_path))
        if df2 is not None and not df2.empty:
            _show_dashboard(df2)
        else:
            st.error("❌ No se pudieron cargar los datos desde la base de datos 2")
            try:
                rel_db2 = dm2.db_path.relative_to(PROJECT_ROOT)
                st.info(f"💡 Verifica que exista y tenga datos: {rel_db2}")
            except Exception:
                st.info(f"💡 Verifica que exista y tenga datos: {dm2.db_path.name}")
    
    def show_models(self, data_manager: DataManager):
        """Muestra módulo de modelos"""
        try:
            _show_models()
        except Exception as e:
            st.error(f"❌ Error cargando módulo de modelos: {e}")
            st.info("💡 Verifica que los archivos de modelos existan en el directorio models/")
    
    def show_radar(self, data_manager: DataManager):
        """Muestra gráfico radar"""
        cmp_df = data_manager.load_model_results()
        if cmp_df is not None and not cmp_df.empty:
            radar_chart.render(cmp_df, key_prefix="radar_")
        else:
            st.error("❌ No hay datos de modelos para el gráfico radar")
            st.info(f"💡 Verifica que exista: {data_manager.model_results_path.name}")
    
    def show_violin(self, data_manager: DataManager):
        """Muestra gráfico violín"""
        df = data_manager.load_data(cache_key=str(data_manager.db_path))
        if df is not None and not df.empty:
            violin_chart.render(df, key_prefix="violin_")
        else:
            st.error("❌ No hay datos para el gráfico violín")
            try:
                rel_dir = DATA_DIR.relative_to(PROJECT_ROOT)
                st.info(f"💡 Verifica que exista una base de datos en: {rel_dir}")
            except Exception:
                st.info("💡 Verifica que exista una base de datos en: data/processed/")


def main():
    """Aplicación principal optimizada"""
    try:
        # Inicialización
        data_manager = DataManager()
        nav_manager = NavigationManager()
        
        # Navegación
        selected_section = nav_manager.render_sidebar(data_manager)
        
        # Contenido principal
        if selected_section in nav_manager.sections:
            nav_manager.sections[selected_section](data_manager)
        else:
            st.error(f"❌ Sección '{selected_section}' no encontrada")
    
    except Exception as e:
        logger.error(f"Error crítico en main: {e}", exc_info=True)
        st.error("❌ Error crítico en la aplicación")
        # Evitar mostrar traceback con rutas absolutas en UI
        st.code(str(e))


if __name__ == "__main__":
    main()