import streamlit as st
import pandas as pd
import sqlite3
from pathlib import Path
import sys
import logging
import traceback
import hashlib
import os
from typing import Optional
from streamlit_autorefresh import st_autorefresh
from dotenv import load_dotenv
import subprocess
import shlex
import time
from subprocess import Popen, PIPE, STDOUT

# Cargar variables de entorno
load_dotenv()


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


def run_creator_script(script_path: Path, timeout: int = 600) -> dict:
    """Ejecuta de forma segura un script Python externo y captura salida.

    Devuelve un dict con keys: returncode, stdout, stderr, duration_seconds
    """
    # Validar ruta
    validated = validate_path(script_path, ROOT)
    if not validated.exists():
        raise FileNotFoundError(f"Script no encontrado: {validated}")

    # Use list args to avoid shell quoting issues on Windows
    cmd_list = [sys.executable, str(validated)]
    security_logger.info(f"Ejecutando script: {' '.join(cmd_list)}")
    start = time.time()
    try:
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        proc = subprocess.run(
            cmd_list,
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
        )
        stdout = proc.stdout or ""
        stderr = proc.stderr or ""
        duration = time.time() - start
        return {
            "returncode": proc.returncode,
            "stdout": stdout,
            "stderr": stderr,
            "duration_seconds": duration,
        }
    except subprocess.TimeoutExpired as e:
        security_logger.error(f"Timeout ejecutando script: {e}")
        return {
            "returncode": -1,
            "stdout": getattr(e, 'stdout', '') or '',
            "stderr": getattr(e, 'stderr', str(e)) or '',
            "duration_seconds": time.time() - start,
        }
    except Exception as e:
        security_logger.exception("Error ejecutando script externo")
        return {
            "returncode": None,
            "stdout": "",
            "stderr": str(e),
            "duration_seconds": time.time() - start,
        }


def run_creator_script_stream(script_path: Path, on_line=None, timeout: Optional[int] = None) -> dict:
    """Ejecuta un script Python y stream de su salida línea a línea llamando on_line(line).

    Devuelve dict similar a run_creator_script al finalizar.
    """
    validated = validate_path(script_path, ROOT)
    if not validated.exists():
        raise FileNotFoundError(f"Script no encontrado: {validated}")

    cmd_list = [sys.executable, str(validated)]
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    start = time.time()
    try:
        proc = Popen(cmd_list, stdout=PIPE, stderr=STDOUT, env=env, text=True, bufsize=1)
        aggregated = []
        try:
            # Read lines as they come
            for line in proc.stdout:
                if line is None:
                    continue
                cleaned = line.rstrip('\n')
                aggregated.append(cleaned)
                if on_line:
                    try:
                        on_line(cleaned)
                    except Exception:
                        security_logger.exception("Error en callback on_line")
            proc.wait()
        finally:
            try:
                proc.stdout.close()
            except Exception:
                pass

        duration = time.time() - start
        return {
            "returncode": proc.returncode,
            "stdout": "\n".join(aggregated),
            "stderr": "",
            "duration_seconds": duration,
        }
    except Exception as e:
        security_logger.exception("Error ejecutando script en streaming")
        return {
            "returncode": None,
            "stdout": "\n".join(aggregated) if 'aggregated' in locals() else "",
            "stderr": str(e),
            "duration_seconds": time.time() - start,
        }


def compute_file_hash(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            h.update(chunk)
    return h.hexdigest()


def verify_file_integrity(filepath: Path) -> bool:
    """Verifica existencia y permisos de archivo"""
    if not filepath.exists():
        security_logger.error(f"Archivo no encontrado: {filepath}")
        return False
    if not os.access(filepath, os.R_OK):
        security_logger.error(f"Sin permisos de lectura: {filepath}")
        return False
    try:
        file_hash = compute_file_hash(filepath)
        security_logger.info(f"Verificación - {filepath.name}: {file_hash[:16]}...")
    except Exception:
        security_logger.exception("Error calculando hash de archivo")
        return False
    return True


def find_latest_db() -> Optional[Path]:
    processed_dir = ROOT / "data" / "processed"
    if not processed_dir.exists():
        return None
    candidates = list(processed_dir.glob("airline_passenger_satisfaction*.db"))
    if not candidates:
        return None
    return max(candidates, key=lambda p: p.stat().st_mtime)

@st.cache_data(show_spinner=False, ttl=3600)
def load_data() -> Optional[pd.DataFrame]:
    """
    Carga de datos robusta manteniendo la lógica en app.
    Busca la base en rutas comunes para funcionar en local y Docker.
    """
    try:
        # Look for any database files in data/processed that match the project DB name
        processed_dir = ROOT / "data" / "processed"
        candidates = []
        if processed_dir.exists():
            candidates = list(processed_dir.glob("airline_passenger_satisfaction*.db"))

        # Fallback to previous locations if processed_dir not present or no matches
        if not candidates:
            possible_paths = [
                ROOT / "data" / "processed" / "airline_passenger_satisfaction.db",
                Path("data") / "processed" / "airline_passenger_satisfaction.db",
                Path.cwd() / "data" / "processed" / "airline_passenger_satisfaction.db",
            ]
            candidates = [p for p in possible_paths if p.exists()]

        # Choose the most recently modified candidate if multiple exist
        db_path = None
        if candidates:
            db_path = max(candidates, key=lambda p: p.stat().st_mtime)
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
        # Log full traceback for easier debugging
        st.error(f"❌ Error de base de datos: {str(e)}")
        logger.exception("Database error while loading data")
        security_logger.exception("Error de base de datos al cargar datos")
        return None
    except Exception as e:
        # Catch-all: include traceback and exception type to avoid opaque messages like '1'
        tb = traceback.format_exc()
        st.error(f"❌ Error inesperado al cargar datos: {str(e)}")
        logger.exception("Unexpected error loading data")
        security_logger.error(f"Error inesperado al cargar datos: {repr(e)}\n{tb}")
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


    # Load data early (used by the dashboard)
    df = load_data()

    # Validate
    if not validate_data(df):
        st.error("❌ No se pudieron cargar los datos necesarios. Verifica la base de datos.")
        return

    # Tab-like header buttons (main area)
    st.markdown("---")
    if "active_tab" not in st.session_state:
        st.session_state["active_tab"] = "dashboard"

    t1, t2, t3 = st.columns([1, 1, 1])
    with t1:
        if st.button("✈️ Airline Passenger Satisfaction Analysis", key="tab_dashboard"):
            st.session_state["active_tab"] = "dashboard"
    with t2:
        if st.button("Generador de datos sintéticos", key="tab_generator"):
            st.session_state["active_tab"] = "generator"
    with t3:
        if st.button("Modelos Avanzados", key="tab3"):
            st.session_state["active_tab"] = "tab3"

    st.markdown("---")

    # Render content based on the active tab
    active = st.session_state.get("active_tab", "dashboard")

    if active == "dashboard":
        show_dashboard(df)
    elif active == "tab3":
        st.header("Tab 3 — En desarrollo")
        st.info("Espacio reservado para trabajo futuro")

    # No generator note in the sidebar by design

    # Generator tab page: show button and run immediately when clicked
    if active == "generator":
        st.header("Generador de datos sintéticos")
        if env_mode != 'development':
            st.info("El generador solo está disponible en modo development")
        else:
            script_rel = ROOT / "data" / "processed" / "Creator_data.py"
            if st.button("Generar/Actualizar BD (Creator_data)"):
                st.info("Iniciando generador — los logs aparecerán abajo en tiempo real")
                log_placeholder = st.empty()
                log_lines = []

                def on_line(line: str):
                    log_lines.append(line)
                    log_placeholder.code("\n".join(log_lines), language='')

                result = run_creator_script_stream(script_rel, on_line=on_line, timeout=1800)

                rc = result.get("returncode")
                if rc is not None:
                    if rc == 0:
                        st.success(f"Script ejecutado correctamente en {result['duration_seconds']:.1f}s")
                    else:
                        st.error(f"Script devolvió código {rc}")

                    try:
                        st.cache_data.clear()
                    except Exception:
                        try:
                            st.cache_clear()
                        except Exception:
                            pass

                    st.info("Generador terminado — revisa la salida arriba.")

                latest = find_latest_db()
                if latest:
                    st.write(f"Intentando cargar: {latest}")
                    try:
                        try:
                            st.cache_data.clear()
                        except Exception:
                            try:
                                st.cache_clear()
                            except Exception:
                                pass
                        new_df = load_data()
                        if new_df is not None:
                            st.subheader(f"Vista previa de los datos generados — {latest.name}")
                            st.write(f"Ruta: {latest}")
                            try:
                                conn = sqlite3.connect(str(latest))
                                cur = conn.cursor()
                                cur.execute("SELECT COUNT(*) FROM airline_passenger_satisfaction")
                                total = cur.fetchone()[0]
                                conn.close()
                                st.write(f"Filas en la tabla: {total}")
                            except Exception:
                                pass
                            st.dataframe(new_df.head(200))
                        else:
                            st.warning("No se pudieron cargar los datos recién generados. Revisa la salida del script.")
                    except Exception as e:
                        security_logger.exception("Error cargando DB especificada")
                        st.error(f"Error cargando {latest}: {e}")


if __name__ == "__main__":
    main()