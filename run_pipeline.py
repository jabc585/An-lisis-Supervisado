import os
import signal
import subprocess
import sys
import time
from pathlib import Path
import tempfile
import papermill as pm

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
# FUNCIONES DE ETL
# ==============================

def run_etl_notebook():
    """Ejecuta el notebook ETL sin guardar salida (usa archivo temporal)"""
    print("=" * 60)
    print(f"[ETL] Ejecutando notebook: {EXTERNAL_NB}")
    print("=" * 60)
    
    if not EXTERNAL_NB.exists():
        print(f"[ERROR] No se encontró el notebook: {EXTERNAL_NB}")
        sys.exit(1)
    
    # Crear directorio procesado si no existe
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    
    # Usar archivo temporal para salida (se autodestruye)
    with tempfile.NamedTemporaryFile(suffix=".ipynb", delete=True) as tmp:
        output_path = tmp.name
        try:
            pm.execute_notebook(
                input_path=str(EXTERNAL_NB),
                output_path=output_path,
                parameters={},
                kernel_name="python3",  # más explícito
            )
            print("[ETL] ✓ Notebook ejecutado exitosamente")
        except Exception as e:
            print(f"[ERROR] Falló la ejecución del notebook ETL: {e}")
            sys.exit(1)


def run_sql_creator():
    """Ejecuta el script SQL creator"""
    print("=" * 60)
    print(f"[SQL] Ejecutando script: {SQL_SCRIPT}")
    print("=" * 60)
    
    if not SQL_SCRIPT.exists():
        print(f"[ERROR] No se encontró el script: {SQL_SCRIPT}")
        sys.exit(1)
    
    try:
        subprocess.check_call([sys.executable, str(SQL_SCRIPT)])
        print("[SQL] ✓ Script finalizado exitosamente")
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Falló la ejecución del script SQL: {e}")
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
    """Inicia el backend FastAPI"""
    host = os.getenv("HOST", "0.0.0.0")
    port = os.getenv("PORT", "8000")
    
    print("=" * 60)
    print("[BACKEND] Iniciando servidor FastAPI...")
    print("=" * 60)
    print(f"[BACKEND] URL: http://{host}:{port}")
    print(f"[BACKEND] Docs: http://{host}:{port}/docs")
    
    cmd = [
        sys.executable, "-m", "uvicorn", BACKEND_MODULE,
        "--host", host,
        "--port", port,
    ]
    if dev_mode:
        cmd.append("--reload")
    
    return subprocess.Popen(cmd, stdout=sys.stdout, stderr=sys.stderr)


def start_frontend():
    """Inicia la app Streamlit"""
    ui_port = os.getenv("UI_PORT", "8501")
    
    print("=" * 60)
    print("[FRONTEND] Iniciando Streamlit...")
    print("=" * 60)
    
    if not FRONTEND_APP.exists():
        print(f"[ERROR] App frontend no encontrada: {FRONTEND_APP}")
        return None
    
    print(f"[FRONTEND] URL: http://localhost:{ui_port}")
    
    return subprocess.Popen([
        "streamlit", "run", str(FRONTEND_APP),
        "--server.address=0.0.0.0",
        "--server.port", ui_port,
        "--server.headless=true"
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

    # Configuración de entorno
    os.environ.setdefault("PYTHONUNBUFFERED", "1")
    os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
    os.chdir(str(ROOT))
    print(f"[INFO] Directorio de trabajo: {ROOT}")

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