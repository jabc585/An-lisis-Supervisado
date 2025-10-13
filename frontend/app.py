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
        # Ensure subprocess uses UTF-8 for stdout/stderr to avoid encoding errors on Windows
        env = os.environ.copy()
        env.update({"PYTHONIOENCODING": "utf-8"})
        # Force decoding with utf-8 and replace errors to avoid UnicodeDecodeError
        proc = subprocess.run(
            cmd_list,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            env=env,
        )
        duration = time.time() - start
        security_logger.info(f"Script finalizado con código {proc.returncode} en {duration:.1f}s")
        # Ensure stdout/stderr are strings (not None) to avoid callers slicing None
        stdout = proc.stdout if proc.stdout is not None else ""
        stderr = proc.stderr if proc.stderr is not None else ""
        return {
            "returncode": proc.returncode,
            "stdout": stdout,
            "stderr": stderr,
            "duration_seconds": duration,
        }
    except subprocess.TimeoutExpired as e:
        duration = time.time() - start
        security_logger.error(f"Timeout ejecutando script: {e}")
        return {"returncode": -1, "stdout": e.stdout or "", "stderr": str(e), "duration_seconds": duration}


def run_creator_script_stream(script_path: Path, on_line=None, timeout: int = None) -> dict:
    """Run a script and stream its stdout/stderr line-by-line.

    on_line: callable(line: str) -> None called for every output line.
    Returns same dict as run_creator_script but streaming lines via callback.
    """
    validated = validate_path(script_path, ROOT)
    if not validated.exists():
        raise FileNotFoundError(f"Script no encontrado: {validated}")

    cmd_list = [sys.executable, str(validated)]
    security_logger.info(f"Streaming script: {' '.join(cmd_list)}")
    env = os.environ.copy()
    env.update({"PYTHONIOENCODING": "utf-8"})

    start = time.time()
    # Use Popen to read lines as they arrive
    proc = Popen(cmd_list, stdout=PIPE, stderr=STDOUT, bufsize=1, text=True, env=env)
    collected = []
    try:
        # Iterate over lines as they come
        for raw_line in proc.stdout:
            if raw_line is None:
                continue
            line = raw_line.rstrip("\n")
            collected.append(line)
            if on_line:
                try:
                    on_line(line)
                except Exception:
                    security_logger.exception("on_line callback raised")

        proc.wait(timeout=timeout)
    except Exception as e:
        # If something goes wrong, try to terminate
        try:
            proc.kill()
        except Exception:
            pass
        duration = time.time() - start
        security_logger.error(f"Error streaming script: {e}")
        return {"returncode": getattr(proc, 'returncode', -1), "stdout": "\n".join(collected), "stderr": str(e), "duration_seconds": duration}

    duration = time.time() - start
    return {"returncode": proc.returncode, "stdout": "\n".join(collected), "stderr": "", "duration_seconds": duration}


def find_latest_db() -> Optional[Path]:
    """Return the most recently modified airline_passenger_satisfaction*.db in data/processed or None."""
    processed_dir = ROOT / "data" / "processed"
    if not processed_dir.exists():
        return None
    candidates = list(processed_dir.glob("airline_passenger_satisfaction*.db"))
    if not candidates:
        return None
    return max(candidates, key=lambda p: p.stat().st_mtime)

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


def main():
    """Aplicación principal que controla la navegación y módulos"""
    # Log de inicio
    security_logger.info("Iniciando aplicación Streamlit")
    env_mode = os.getenv("ENV", "development")
    security_logger.info(f"Modo: {env_mode}")
    
    # Título principal
    #st.title("✈️ Airline Passenger Satisfaction Analysis")

    # Sidebar para navegación
    st.sidebar.image("https://cdn-icons-png.flaticon.com/512/829/829445.png", width=80)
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

    # Botón para generar/actualizar datos sintéticos usando data/processed/Creator_data.py
    if env_mode == 'development':
        st.sidebar.markdown("---")
        st.sidebar.subheader("Generador de datos sintéticos")
        creator_button = st.sidebar.button("Generar/Actualizar BD (Creator_data)")
        if creator_button:
            # Use session state to show a confirmation UI on the next rerun.
            st.session_state.setdefault("creator_pending", True)

        # If a pending confirmation exists, show the confirmation UI.
        if st.session_state.get("creator_pending"):
            st.warning("Vas a ejecutar el generador de datos. Esto puede sobrescribir o añadir registros a la base de datos. ¿Deseas continuar?")
            col1, col2 = st.columns([1, 1])
            with col1:
                if st.button("Confirmar ejecución", key="confirm_creator"):
                    # clear pending flag immediately to avoid duplicate runs on rerun
                    st.session_state["creator_pending"] = False
                    # Use project ROOT so we reference the repository-level data/processed
                    script_rel = ROOT / "data" / "processed" / "Creator_data.py"
                    try:
                        st.info("Iniciando generador — los logs aparecerán abajo en tiempo real")
                        log_placeholder = st.empty()
                        # Use a simple textarea-like display (markdown with code block)
                        log_lines = []

                        def on_line(line: str):
                            log_lines.append(line)
                            # update the placeholder with a code block for readability
                            log_placeholder.code("\n".join(log_lines), language='')

                        # Run streaming process (this will block the request, but Streamlit will show updates)
                        result = run_creator_script_stream(script_rel, on_line=on_line, timeout=1800)

                        # Final notification: show only when we have a definitive return code
                        rc = result.get("returncode")
                        if rc is not None:
                            if rc == 0:
                                st.success(f"Script ejecutado correctamente en {result['duration_seconds']:.1f}s")
                            else:
                                st.error(f"Script devolvió código {rc}")

                            # Forzar recarga de cachés para que load_data vea la nueva BD
                            try:
                                st.cache_data.clear()
                            except Exception:
                                try:
                                    st.cache_clear()
                                except Exception:
                                    pass

                            st.info("Generador terminado — revisa la salida arriba.")

                        # Try to load and display the newly created/updated DB (pick the latest matching file)
                        try:
                            st.info("Cargando datos generados...")
                            latest = find_latest_db()
                            if latest is None:
                                st.warning("No se encontró ningún archivo de base de datos en data/processed.")
                            else:
                                st.write(f"Intentando cargar: {latest}")
                                try:
                                    # Clear the cache and call load_data to force reload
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
                                        st.write(f"Última modificación: {latest.stat().st_mtime}")
                                        # show counts
                                        try:
                                            import sqlite3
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
                        except Exception as e:
                            security_logger.exception("Error al localizar o cargar la BD después de generar")
                            st.error(f"Error cargando datos generados: {e}")

                    except Exception as e:
                        security_logger.exception("Error al ejecutar Creator_data.py en modo streaming")
                        st.error(f"Error ejecutando script: {e}")
            with col2:
                if st.button("Cancelar", key="cancel_creator"):
                    st.session_state["creator_pending"] = False
                    st.info("Ejecución cancelada por el usuario.")
    else:
        # No mostrar el botón en producción
        st.sidebar.info("Generador de datos (solo disponible en modo development)")


if __name__ == "__main__":
    main()