import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)

class DataLoader:
    """Cargador de datos optimizado con caching inteligente"""
    
    def __init__(self):
        self.project_root = Path(__file__).parents[2]
        self.db_patterns = [
            "airline_passenger_satisfaction*.db",
            "satisfaction_*.db"
        ]
    
    def _discover_databases(self) -> List[Path]:
        """Descubre automáticamente bases de datos disponibles"""
        databases = []
        search_paths = [
            self.project_root / "data" / "processed",
            Path.cwd() / "data" / "processed",
            Path("data") / "processed"
        ]
        
        for base_path in search_paths:
            if base_path.exists():
                for pattern in self.db_patterns:
                    databases.extend(base_path.glob(pattern))
        
        return sorted(databases, key=lambda p: p.stat().st_mtime, reverse=True)
    
    @st.cache_data(show_spinner="🔄 Cargando datos...", ttl=3600)
    def load_data(_self) -> Optional[pd.DataFrame]:
        """Carga datos con múltiples estrategias de fallback"""
        try:
            databases = _self._discover_databases()
            
            if not databases:
                st.error("❌ No se encontraron bases de datos")
                return None
            
            # Usar la BD más reciente
            latest_db = databases[0]
            st.info(f"📁 Usando: {latest_db.name}")
            
            with sqlite3.connect(str(latest_db)) as conn:
                # Validar estructura mínima
                tables = pd.read_sql_query(
                    "SELECT name FROM sqlite_master WHERE type='table'", conn
                )
                
                if 'airline_passenger_satisfaction' not in tables['name'].values:
                    st.error("❌ Tabla principal no encontrada")
                    return None
                
                df = pd.read_sql_query("SELECT * FROM airline_passenger_satisfaction", conn)
            
            if df.empty:
                st.warning("⚠️ Base de datos vacía")
                return None
            
            logger.info(f"✅ Datos cargados: {len(df):,} registros")
            return _self.preprocess_data(df)
            
        except Exception as e:
            logger.error(f"Error carga datos: {e}")
            st.error(f"❌ Error crítico: {str(e)}")
            return None
    
    def preprocess_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Preprocesamiento optimizado en lote"""
        df_processed = df.copy()
        
        # Normalización de columnas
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
                numeric_ratings = df_processed[rating_features].apply(pd.to_numeric, errors='coerce')
                df_processed['Overall_Rating'] = numeric_ratings.mean(axis=1).round(2)
        
        # Optimizar tipos de datos
        df_processed = self._optimize_dtypes(df_processed)
        
        return df_processed
    
    def _extract_rating_features(self, df: pd.DataFrame) -> List[str]:
        """Extrae características de rating automáticamente"""
        rating_keywords = ['service', 'rating', 'quality', 'satisfaction', 'score']
        return [
            col for col in df.columns 
            if any(keyword in col.lower() for keyword in rating_keywords)
            and col != 'Satisfaction'
        ]
    
    def _optimize_dtypes(self, df: pd.DataFrame) -> pd.DataFrame:
        """Optimiza tipos de datos para reducir memoria"""
        for col in df.columns:
            if df[col].dtype == 'object':
                # Convertir a categoría si tiene pocos valores únicos
                if df[col].nunique() / len(df) < 0.5:
                    df[col] = df[col].astype('category')
            elif 'int' in str(df[col].dtype):
                # Downcast integers
                df[col] = pd.to_numeric(df[col], downcast='integer')
            elif 'float' in str(df[col].dtype):
                # Downcast floats
                df[col] = pd.to_numeric(df[col], downcast='float')
        
        return df

# Instancia global para reutilización
data_loader = DataLoader()

# Funciones de interfaz compatibles
@st.cache_data(show_spinner=False, ttl=3600)
def load_data() -> Optional[pd.DataFrame]:
    return data_loader.load_data()

def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    return data_loader.preprocess_data(df)