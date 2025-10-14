import os
import signal
import subprocess
import sys
import time
from pathlib import Path
import tempfile
import papermill as pm
import logging
import hashlib
from typing import Optional
from dotenv import load_dotenv

# ==============================
# CONFIGURACIÓN DE SEGURIDAD
# ==============================

# Cargar variables de entorno desde .env
load_dotenv()

# Configurar logging de seguridad
log_level = os.getenv("LOG_LEVEL", "INFO")
logging.basicConfig(
    level=getattr(logging, log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("pipeline_security.log")
    ]
)
security_logger = logging.getLogger("security")

# Whitelist de hosts y puertos permitidos
ALLOWED_HOSTS = {"127.0.0.1", "localhost", "0.0.0.0"}
ALLOWED_PORT_RANGE = range(8000, 9000)

# Timeouts de seguridad (en segundos)
MAX_NOTEBOOK_TIMEOUT = int(os.getenv("MAX_NOTEBOOK_EXECUTION_TIME", "300"))
MAX_SCRIPT_TIMEOUT = int(os.getenv("MAX_SCRIPT_EXECUTION_TIME", "180"))

# ==============================
# CONFIGURACIÓN DE RUTAS
# ==============================
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
EXTERNAL_NB = DATA_DIR / "external" / "ETL.ipynb"
PROCESSED_DIR = DATA_DIR / "processed"
SQL_SCRIPT = PROCESSED_DIR / "SQL_creator.py"
DB_PATH = PROCESSED_DIR / "airline_passenger_satisfaction.db"
# Rutas de servicios
BACKEND_MODULE = "backend.app.main:app"
FRONTEND_APP = ROOT / "frontend" / "app.py"

# ==============================
# FUNCIONES DE VALIDACIÓN Y SEGURIDAD
# ==============================

def validate_path(path: Path, base_dir: Path = ROOT) -> Path:
    """Valida que una ruta esté dentro del directorio base del proyecto (previene path traversal)"""
    try:
        resolved_path = path.resolve()
        resolved_base = base_dir.resolve()
        
        # Verificar que el path está dentro del directorio base
        if not str(resolved_path).startswith(str(resolved_base)):
            security_logger.error(f"Path traversal attempt detected: {path}")
            raise ValueError(f"Path no permitido: {path}")
        
        return resolved_path
    except Exception as e:
        security_logger.error(f"Error validando path: {e}")
        raise


def validate_host(host: str) -> str:
    """Valida que el host esté en la whitelist"""
    if host not in ALLOWED_HOSTS:
        security_logger.warning(f"Host no permitido: {host}. Usando 127.0.0.1")
        return "127.0.0.1"
    return host


def validate_port(port: str) -> int:
    """Valida que el puerto esté en el rango permitido"""
    try:
        port_int = int(port)
        if port_int not in ALLOWED_PORT_RANGE:
            security_logger.warning(f"Puerto fuera de rango: {port}. Usando 8000")
            return 8000
        return port_int
    except ValueError:
        security_logger.error(f"Puerto inválido: {port}")
        return 8000


def compute_file_hash(filepath: Path) -> str:
    """Calcula el hash SHA256 de un archivo para verificación de integridad"""
    sha256_hash = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except Exception as e:
        security_logger.error(f"Error calculando hash de {filepath}: {e}")
        return ""


def verify_file_integrity(filepath: Path) -> bool:
    """Verifica que el archivo existe y es legible"""
    if not filepath.exists():
        security_logger.error(f"Archivo no encontrado: {filepath}")
        return False
    
    if not filepath.is_file():
        security_logger.error(f"No es un archivo válido: {filepath}")
        return False
    
    # Verificar permisos de lectura
    if not os.access(filepath, os.R_OK):
        security_logger.error(f"Sin permisos de lectura: {filepath}")
        return False
    
    # Log del hash para auditoría
    file_hash = compute_file_hash(filepath)
    security_logger.info(f"Verificación de integridad - {filepath.name}: {file_hash[:16]}...")
    
    return True


def sanitize_environment_vars():
    """Sanitiza y valida variables de entorno críticas"""
    env_mode = os.getenv("ENV", "development")
    
    if env_mode == "production":
        security_logger.info("Modo PRODUCCIÓN activado")
        # En producción, forzar configuración segura
        if os.getenv("HOST") == "0.0.0.0":
            security_logger.warning("HOST 0.0.0.0 no recomendado en producción. Considera usar 127.0.0.1")
    else:
        security_logger.info("Modo DESARROLLO activado")


# ==============================
# FUNCIONES DE ETL
# ==============================

def run_etl_notebook():
    """Ejecuta el notebook ETL sin guardar salida (usa archivo temporal)"""
    print("=" * 60)
    print(f"[ETL] Ejecutando notebook: {EXTERNAL_NB}")
    print("=" * 60)
    
    # Validar ruta del notebook
    try:
        validated_nb = validate_path(EXTERNAL_NB)
    except ValueError as e:
        security_logger.error(f"Validación de ruta falló: {e}")
        print(f"[ERROR] Ruta de notebook no válida")
        sys.exit(1)
    
    # Verificar integridad del archivo
    if not verify_file_integrity(validated_nb):
        print(f"[ERROR] No se encontró o no es accesible el notebook: {validated_nb}")
        sys.exit(1)
    
    # Crear directorio procesado si no existe
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    
    security_logger.info(f"Iniciando ejecución de notebook: {validated_nb.name}")
    
    # Usar archivo temporal para salida (se autodestruye)
    with tempfile.NamedTemporaryFile(suffix=".ipynb", delete=False) as tmp:
        output_path = tmp.name
    
    try:
        # Ejecutar con timeout
        pm.execute_notebook(
            input_path=str(validated_nb),
            output_path=output_path,
            parameters={},
            kernel_name="python3",
            engine_name=None,
            request_save_on_cell_execute=True,
            prepare_only=False,
            progress_bar=True,
            log_output=False,
            cwd=None,
            startup_timeout=None,
            report_mode=False,
            autosave_cell_every=30,
            engine_kwargs={'timeout': MAX_NOTEBOOK_TIMEOUT}
        )
        print("[ETL] ✓ Notebook ejecutado exitosamente")
        security_logger.info("Notebook ejecutado correctamente")
    except pm.exceptions.PapermillExecutionError as e:
        security_logger.error(f"Error de ejecución en notebook: {e}")
        print(f"[ERROR] Falló la ejecución del notebook ETL: {e}")
        sys.exit(1)
    except Exception as e:
        security_logger.error(f"Error inesperado ejecutando notebook: {e}")
        print(f"[ERROR] Error inesperado: {e}")
        sys.exit(1)


def run_sql_creator():
    """Ejecuta el script SQL creator con validaciones de seguridad"""
    print("=" * 60)
    print(f"[SQL] Ejecutando script: {SQL_SCRIPT}")
    print("=" * 60)
    
    # Validar ruta del script
    try:
        validated_script = validate_path(SQL_SCRIPT)
    except ValueError as e:
        security_logger.error(f"Validación de ruta falló: {e}")
        print(f"[ERROR] Ruta de script no válida")
        sys.exit(1)
    
    # Verificar integridad del archivo
    if not verify_file_integrity(validated_script):
        print(f"[ERROR] No se encontró el script: {validated_script}")
        sys.exit(1)
    
    security_logger.info(f"Iniciando ejecución de script: {validated_script.name}")
    
    try:
        # Ejecutar script con timeout y argumentos validados
        result = subprocess.run(
            [sys.executable, str(validated_script)],
            timeout=MAX_SCRIPT_TIMEOUT,
            capture_output=True,
            text=True,
            check=True
        )
        print("[SQL] ✓ Script finalizado exitosamente")
        security_logger.info("Script SQL ejecutado correctamente")
        
        # Log de salida para debugging (opcional)
        if result.stdout:
            security_logger.debug(f"Salida del script: {result.stdout[:200]}")
            
    except subprocess.TimeoutExpired:
        security_logger.error(f"Timeout ejecutando script SQL (>{MAX_SCRIPT_TIMEOUT}s)")
        print(f"[ERROR] Script SQL excedió el tiempo límite de {MAX_SCRIPT_TIMEOUT}s")
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        security_logger.error(f"Error ejecutando script SQL: {e.stderr}")
        print(f"[ERROR] Falló la ejecución del script SQL: {e}")
        sys.exit(1)
    except Exception as e:
        security_logger.error(f"Error inesperado: {e}")
        print(f"[ERROR] Error inesperado: {e}")
        sys.exit(1)


def verify_database():
    """Verifica que la base de datos exista"""
    if DB_PATH.exists():
        print(f"[DB] ✓ Base de datos encontrada: {DB_PATH}")
        return True
    else:
        print(f"[DB] ✗ Base de datos NO encontrada: {DB_PATH}")
        return False



# ==============================
# FUNCIONES DE SERVICIOS
# ==============================

def start_backend(dev_mode: bool = True):
    """Inicia el backend FastAPI con validaciones de seguridad"""
    # Validar y sanitizar host y puerto
    raw_host = os.getenv("HOST", "127.0.0.1")
    raw_port = os.getenv("PORT", "8000")
    
    host = validate_host(raw_host)
    port = validate_port(raw_port)
    
    security_logger.info(f"Iniciando backend en {host}:{port} (dev_mode={dev_mode})")
    
    print("=" * 60)
    print("[BACKEND] Iniciando servidor FastAPI...")
    print("=" * 60)
    print(f"[BACKEND] URL: http://{host}:{port}")
    print(f"[BACKEND] Docs: http://{host}:{port}/docs")
    
    if host == "0.0.0.0":
        print("[ADVERTENCIA] Backend expuesto en todas las interfaces de red")
        security_logger.warning("Backend configurado en 0.0.0.0 - accesible desde red externa")
    
    cmd = [
        sys.executable, "-m", "uvicorn", BACKEND_MODULE,
        "--host", host,
        "--port", str(port),
        "--log-level", "info"
    ]
    
    if dev_mode:
        cmd.append("--reload")
    else:
        # En producción, agregar configuraciones más seguras
        cmd.extend(["--workers", "2", "--limit-concurrency", "100"])
    
    return subprocess.Popen(cmd, stdout=sys.stdout, stderr=sys.stderr)


def start_frontend():
    """Inicia la app Streamlit con validaciones de seguridad"""
    raw_ui_port = os.getenv("UI_PORT", "8501")
    ui_port = validate_port(raw_ui_port)
    
    print("=" * 60)
    print("[FRONTEND] Iniciando Streamlit...")
    print("=" * 60)
    
    # Validar que el archivo de la app existe
    try:
        validated_app = validate_path(FRONTEND_APP)
    except ValueError as e:
        security_logger.error(f"Ruta de frontend no válida: {e}")
        print(f"[ERROR] Ruta de frontend no válida")
        return None
    
    if not verify_file_integrity(validated_app):
        print(f"[ERROR] App frontend no encontrada: {validated_app}")
        return None
    
    security_logger.info(f"Iniciando frontend en puerto {ui_port}")
    print(f"[FRONTEND] URL: http://localhost:{ui_port}")
    
    # Determinar host basado en entorno
    env_mode = os.getenv("ENV", "development")
    server_address = "127.0.0.1" if env_mode == "production" else "0.0.0.0"
    
    if server_address == "0.0.0.0":
        security_logger.warning("Frontend expuesto en 0.0.0.0")
    
    return subprocess.Popen([
        "streamlit", "run", str(validated_app),
        f"--server.address={server_address}",
        "--server.port", str(ui_port),
        "--server.headless=true",
        "--server.enableCORS=false",
        "--server.enableXsrfProtection=true"
    ], stdout=sys.stdout, stderr=sys.stderr)


# ==============================
# GESTIÓN DE PROCESOS Y CIERRE
# ==============================

class ProcessManager:
    def __init__(self):
        self.processes = []
        # Registrar cierre limpio con Ctrl+C
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def add(self, name: str, proc: subprocess.Popen):
        self.processes.append((name, proc))

    def _signal_handler(self, signum, frame):
        print(f"\n\n[INFO] Señal {signum} recibida. Deteniendo servicios...")
        self.stop_all()
        sys.exit(0)

    def stop_all(self):
        for name, proc in self.processes:
            if proc.poll() is None:
                print(f"[INFO] Deteniendo {name}...")
                proc.terminate()
        # Esperar a que terminen
        for name, proc in self.processes:
            try:
                proc.wait(timeout=10)
                print(f"[INFO] {name} detenido.")
            except subprocess.TimeoutExpired:
                print(f"[WARN] Forzando cierre de {name}...")
                proc.kill()

    def wait_all(self):
        """Espera hasta que un proceso muera"""
        while True:
            for name, proc in self.processes:
                if proc.poll() is not None:
                    print(f"\n[ALERTA] {name} terminó con código {proc.returncode}")
                    self.stop_all()
                    return
            time.sleep(2)


# ==============================
# FUNCIÓN PRINCIPAL
# ==============================

def main():
    print("\n" + "=" * 60)
    print("🚀 INICIANDO PIPELINE")
    print("=" * 60 + "\n")

    # Sanitizar y validar variables de entorno
    sanitize_environment_vars()
    
    # Configuración de entorno
    os.environ.setdefault("PYTHONUNBUFFERED", "1")
    os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
    
    # Validar directorio de trabajo
    try:
        validated_root = validate_path(ROOT)
        os.chdir(str(validated_root))
        print(f"[INFO] Directorio de trabajo: {validated_root}")
        security_logger.info(f"Pipeline iniciado desde: {validated_root}")
    except Exception as e:
        security_logger.error(f"Error configurando directorio de trabajo: {e}")
        print(f"[ERROR] No se pudo configurar el directorio de trabajo")
        sys.exit(1)

    # Modo: ¿solo ETL o también servicios?
    only_etl = "--only-etl" in sys.argv

    try:
        # 1. Ejecutar ETL
        run_etl_notebook()
        print()

        # 2. Ejecutar SQL creator
        run_sql_creator()
        print()

        # 3. Verificar base de datos
        if not verify_database():
            print("[ERROR] La base de datos no se creó. Abortando.")
            sys.exit(1)
        print()

        if only_etl:
            print("✅ Pipeline ETL completado (modo --only-etl).")
            return

        # 4. Iniciar servicios
        dev_mode = os.getenv("DEV_MODE", "true").lower() == "true"
        backend = start_backend(dev_mode=dev_mode)
        time.sleep(3)  # Esperar a que el backend esté listo

        frontend = start_frontend()
        if frontend is None:
            backend.terminate()
            sys.exit(1)

        # 5. Gestionar procesos
        manager = ProcessManager()
        manager.add("Backend", backend)
        manager.add("Frontend", frontend)

        print("\n" + "=" * 60)
        print("✅ SERVICIOS EN EJECUCIÓN")
        print("=" * 60)
        print(f"\n🔗 Backend: http://localhost:{os.getenv('PORT', '8000')}")
        print(f"📚 Docs:   http://localhost:{os.getenv('PORT', '8000')}/docs")
        print(f"🎨 UI:      http://localhost:{os.getenv('UI_PORT', '8501')}")
        print("\n💡 Usa --only-etl para ejecutar solo el ETL sin levantar servicios")
        print("   Presiona Ctrl+C para detener\n")

        manager.wait_all()

    except Exception as e:
        print(f"\n[CRITICAL] Error inesperado: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()