import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)

# Rutas dinámicas (flotantes) basadas en la ubicación del archivo
MODULES_DIR = Path(__file__).resolve().parent
FRONTEND_ROOT = MODULES_DIR.parent
PROJECT_ROOT = FRONTEND_ROOT.parent
DATA_DIR = PROJECT_ROOT / "data" / "processed"
MODELS_DIR = PROJECT_ROOT / "models"
PLOTS_DIR = PROJECT_ROOT / "docs" / "plots"


class DataLoader:
    """Cargador de datos optimizado con rutas absolutas"""
    
    def __init__(self):
        self.data_dir = DATA_DIR
        self.models_dir = MODELS_DIR
        self.plots_dir = PLOTS_DIR
        self.db_patterns = ["*.db"]  # Patrón más general
    
    def _discover_databases(self) -> List[Path]:
        """Descubre automáticamente bases de datos disponibles"""
        databases = []
        
        # Buscar en el directorio de datos
        if self.data_dir.exists():
            for pattern in self.db_patterns:
                databases.extend(self.data_dir.glob(pattern))
        else:
            logger.warning(f"Directorio de datos no existe: {self.data_dir}")
            # Evitar mostrar ruta absoluta en UI
            try:
                rel_dir = self.data_dir.relative_to(PROJECT_ROOT)
                st.warning(f"⚠️ Directorio de datos no encontrado: {rel_dir}")
            except Exception:
                st.warning("⚠️ Directorio de datos no encontrado: data/processed/")
        
        # Ordenar por fecha de modificación (más reciente primero)
        return sorted(databases, key=lambda p: p.stat().st_mtime, reverse=True)
    
    @st.cache_data(show_spinner="🔄 Cargando datos...", ttl=3600)
    def load_data(_self) -> Optional[pd.DataFrame]:
        """Carga datos con validación robusta"""
        try:
            databases = _self._discover_databases()
            
            if not databases:
                # Evitar mostrar ruta absoluta en UI
                try:
                    rel_dir = _self.data_dir.relative_to(PROJECT_ROOT)
                    st.error(f"❌ No se encontraron bases de datos en: {rel_dir}")
                except Exception:
                    st.error("❌ No se encontraron bases de datos en: data/processed/")
                st.info("💡 Verifica que la ruta sea correcta y contenga archivos .db")
                return None
            
            # Usar la BD más reciente
            latest_db = databases[0]
            st.success(f"📂 Base de datos cargada: `{latest_db.name}`")
            
            with sqlite3.connect(str(latest_db), timeout=10.0) as conn:
                # Listar tablas disponibles
                tables = pd.read_sql_query(
                    "SELECT name FROM sqlite_master WHERE type='table'", conn
                )
                
                if tables.empty:
                    st.error("❌ No se encontraron tablas en la base de datos")
                    return None
                
                # Usar la primera tabla disponible
                table_name = tables['name'].iloc[0]
                st.info(f"📋 Usando tabla: `{table_name}`")
                
                # Cargar datos
                df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
            
            if df.empty:
                st.warning("⚠️ La tabla está vacía")
                return None
            
            logger.info(f"✅ Datos cargados: {len(df):,} registros, {len(df.columns)} columnas")
            return _self.preprocess_data(df)
            
        except sqlite3.Error as e:
            logger.error(f"Error SQLite: {e}")
            st.error(f"❌ Error de base de datos: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Error crítico: {e}", exc_info=True)
            st.error(f"❌ Error inesperado: {str(e)}")
            return None
    
    def preprocess_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Preprocesamiento optimizado en lote"""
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
        
        # Calcular rating global si no existe
        if 'Overall_Rating' not in df_processed.columns:
            rating_features = self._extract_rating_features(df_processed)
            if rating_features:
                numeric_ratings = df_processed[rating_features].apply(
                    pd.to_numeric, errors='coerce'
                )
                df_processed['Overall_Rating'] = numeric_ratings.mean(axis=1).round(2)
        
        # Optimizar tipos de datos
        df_processed = self._optimize_dtypes(df_processed)
        
        return df_processed
    
    def _extract_rating_features(self, df: pd.DataFrame) -> List[str]:
        """Extrae características de rating automáticamente"""
        rating_keywords = ['service', 'rating', 'quality', 'comfort', 'entertainment']
        
        rating_cols = []
        for col in df.columns:
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in rating_keywords):
                if col != 'Satisfaction':
                    rating_cols.append(col)
        
        return rating_cols
    
    def _optimize_dtypes(self, df: pd.DataFrame) -> pd.DataFrame:
        """Optimiza tipos de datos para reducir memoria"""
        for col in df.columns:
            try:
                if df[col].dtype == 'object':
                    # Convertir a categoría si tiene pocos valores únicos
                    unique_ratio = df[col].nunique() / len(df)
                    if unique_ratio < 0.5:
                        df[col] = df[col].astype('category')
                
                elif 'int' in str(df[col].dtype):
                    # Downcast integers
                    df[col] = pd.to_numeric(df[col], downcast='integer')
                
                elif 'float' in str(df[col].dtype):
                    # Downcast floats
                    df[col] = pd.to_numeric(df[col], downcast='float')
            
            except Exception as e:
                logger.warning(f"No se pudo optimizar columna {col}: {e}")
                continue
        
        return df


class ModelResultsLoader:
    """Cargador especializado para resultados de modelos"""
    
    def __init__(self):
        self.models_dir = MODELS_DIR
        self.results_file = self.models_dir / "model_comparison_results_base.csv"
    
    @st.cache_data(show_spinner=False, ttl=300)
    def load_model_results(_self) -> Optional[pd.DataFrame]:
        """Carga resultados de comparación de modelos"""
        try:
            if not _self.results_file.exists():
                logger.warning(f"Archivo no encontrado: {_self.results_file}")
                return None
            
            df = pd.read_csv(_self.results_file)
            
            if df.empty:
                logger.warning("Archivo de resultados está vacío")
                return None
            
            logger.info(f"✅ Resultados cargados: {len(df)} modelos")
            return df
            
        except Exception as e:
            logger.error(f"Error cargando resultados: {e}")
            return None


class PlotPathManager:
    """Gestor de rutas de gráficos"""
    
    def __init__(self):
        self.plots_dir = PLOTS_DIR
    
    def get_plot_path(self, filename: str) -> Optional[Path]:
        """Obtiene ruta de un gráfico específico"""
        plot_path = self.plots_dir / filename
        
        if plot_path.exists():
            return plot_path
        
        logger.warning(f"Gráfico no encontrado: {plot_path}")
        return None
    
    def list_available_plots(self) -> List[str]:
        """Lista todos los gráficos disponibles"""
        if not self.plots_dir.exists():
            return []
        
        return [p.name for p in self.plots_dir.glob("*.png")]


# Instancias globales para reutilización
data_loader = DataLoader()
model_results_loader = ModelResultsLoader()
plot_manager = PlotPathManager()


# Funciones de interfaz compatibles (para retrocompatibilidad)
@st.cache_data(show_spinner=False, ttl=3600)
def load_data() -> Optional[pd.DataFrame]:
    """Función legacy para cargar datos"""
    return data_loader.load_data()


def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    """Función legacy para preprocesar datos"""
    return data_loader.preprocess_data(df)


@st.cache_data(show_spinner=False, ttl=300)
def load_model_results() -> Optional[pd.DataFrame]:
    """Función legacy para cargar resultados de modelos"""
    return model_results_loader.load_model_results()


def get_plot_path(filename: str) -> Optional[Path]:
    """Función legacy para obtener ruta de gráfico"""
    return plot_manager.get_plot_path(filename)