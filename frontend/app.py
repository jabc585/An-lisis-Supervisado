import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path
import sys
import logging
import hashlib
import os
from typing import Optional
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Asegurar que 'frontend/modules' esté importable
sys.path.append(str(Path(__file__).resolve().parent))

from modules.utils import validate_data as _validate_data
from modules.dashboard import show_dashboard as _show_dashboard
from modules.models import show_models as _show_models

# Configuración única de página
st.set_page_config(
    page_title="Airline Passenger Satisfaction",
    page_icon="✈️",
    layout="wide"
)

# Logging de seguridad
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
security_logger = logging.getLogger("security.frontend")

# Funciones de seguridad
ROOT = Path(__file__).resolve().parents[1]

def validate_path(path: Path, base_dir: Path = ROOT) -> Path:
    """Valida que una ruta esté dentro del directorio base (previene path traversal)"""
    try:
        resolved_path = path.resolve()
        resolved_base = base_dir.resolve()
        if not str(resolved_path).startswith(str(resolved_base)):
            security_logger.error(f"Path traversal attempt detected: {path}")
            raise ValueError(f"Path no permitido: {path}")
        return resolved_path
    except Exception as e:
        security_logger.error(f"Error validando path: {e}")
        raise

def compute_file_hash(filepath: Path) -> str:
    """Calcula hash SHA256 para verificación de integridad"""
    sha256_hash = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except Exception as e:
        security_logger.error(f"Error calculando hash: {e}")
        return ""

def verify_file_integrity(filepath: Path) -> bool:
    """Verifica existencia y permisos de archivo"""
    if not filepath.exists():
        security_logger.error(f"Archivo no encontrado: {filepath}")
        return False
    if not os.access(filepath, os.R_OK):
        security_logger.error(f"Sin permisos de lectura: {filepath}")
        return False
    file_hash = compute_file_hash(filepath)
    security_logger.info(f"Verificación - {filepath.name}: {file_hash[:16]}...")
    return True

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
            security_logger.error("No se encontró la base de datos")
            return None
        
        # Validar ruta de base de datos
        try:
            validated_db_path = validate_path(db_path, ROOT)
            if not verify_file_integrity(validated_db_path):
                st.error("❌ Base de datos no accesible")
                security_logger.error(f"Base de datos no accesible: {validated_db_path}")
                return None
        except ValueError as e:
            st.error("❌ Ruta de base de datos no válida")
            security_logger.error(f"Path inválido: {e}")
            return None

        conn = sqlite3.connect(str(validated_db_path), timeout=10.0)
        security_logger.info("Conexión a base de datos establecida")
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='airline_passenger_satisfaction'")
            if not cursor.fetchone():
                st.error("❌ La tabla 'airline_passenger_satisfaction' no existe en la base de datos")
                security_logger.error("Tabla no encontrada en la base de datos")
                return None

            df = pd.read_sql_query("SELECT * FROM airline_passenger_satisfaction", conn)
        finally:
            conn.close()

        if df.empty:
            st.warning("⚠️ La tabla no contiene datos")
            security_logger.warning("Tabla vacía")
            return None

        logger.info(f"Datos cargados: {len(df)} registros")
        return df

    except sqlite3.Error as e:
        st.error(f"❌ Error de base de datos: {str(e)}")
        logger.error(f"Database error: {str(e)}")
        security_logger.error(f"Error de base de datos: {str(e)}")
        return None
    except Exception as e:
        st.error(f"❌ Error inesperado al cargar datos: {str(e)}")
        logger.error(f"Unexpected error loading data: {str(e)}")
        security_logger.error(f"Error inesperado al cargar datos: {str(e)}")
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


def main():
    """Aplicación principal que controla la navegación y módulos"""
    # Log de inicio
    security_logger.info("Iniciando aplicación Streamlit")
    env_mode = os.getenv("ENV", "development")
    security_logger.info(f"Modo: {env_mode}")
    
    # Título principal
    #st.title("✈️ Airline Passenger Satisfaction Analysis")

    # Sidebar para navegación
    st.sidebar.image("/Users/aroamateogomez/Desktop/BootcampIA/Proyecto 6/project-ai-clasificacion_G2/images/logo empresa.png", width=150)
    st.sidebar.title("Navegación")
    app_mode = st.sidebar.selectbox(
        "Selecciona una sección",
        ["Dashboard Principal", "Modelos Base de ML"]
    )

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