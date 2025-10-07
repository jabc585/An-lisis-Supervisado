import os
import subprocess
import sys
import time
from pathlib import Path

import papermill as pm

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
EXTERNAL_NB = DATA_DIR / "external" / "ETL.ipynb"
PROCESSED_DIR = DATA_DIR / "processed"
NB_OUTPUT = PROCESSED_DIR / "ETL_output.ipynb"
SQL_SCRIPT = PROCESSED_DIR / "SQL_creator.py"

BACKEND_MODULE = "backend.app.main:app"
FRONTEND_APP = ROOT / "frontend" / "app.py"


def run_etl_notebook():
    print(f"[ETL] Ejecutando notebook: {EXTERNAL_NB}")
    NB_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    pm.execute_notebook(
        input_path=str(EXTERNAL_NB),
        output_path=str(NB_OUTPUT),
        parameters={},
        kernel_name=None,
    )
    print("[ETL] Notebook ejecutado y guardado en:", NB_OUTPUT)


def run_sql_creator():
    print(f"[SQL] Ejecutando script: {SQL_SCRIPT}")
    subprocess.check_call([sys.executable, str(SQL_SCRIPT)])
    print("[SQL] Script finalizado")


def start_backend():
    print("[BACKEND] Iniciando Uvicorn...")
    # HOST y PORT pueden venir de env o de config interna
    return subprocess.Popen([
        sys.executable, "-m", "uvicorn", BACKEND_MODULE, "--host", os.getenv("HOST", "0.0.0.0"), "--port", os.getenv("PORT", "8000")
    ])


def start_frontend():
    print("[FRONTEND] Iniciando Streamlit...")
    return subprocess.Popen([
        "streamlit", "run", str(FRONTEND_APP), "--server.address=0.0.0.0", "--server.port", os.getenv("UI_PORT", "8501")
    ])


def main():
    os.environ.setdefault("PYTHONUNBUFFERED", "1")
    os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
    os.chdir(str(ROOT))

    # Paso 1: ETL notebook
    run_etl_notebook()

    # Paso 2: SQL creator
    run_sql_creator()

    # Paso 3: Levantar servicios
    backend_proc = start_backend()
    time.sleep(2)
    frontend_proc = start_frontend()

    try:
        # Mantener procesos en primer plano
        while True:
            backend_code = backend_proc.poll()
            frontend_code = frontend_proc.poll()
            if backend_code is not None:
                print(f"[BACKEND] Proceso terminó con código {backend_code}")
                break
            if frontend_code is not None:
                print(f"[FRONTEND] Proceso terminó con código {frontend_code}")
                break
            time.sleep(2)
    finally:
        # Intentar terminar ambos si uno cae
        for p in (backend_proc, frontend_proc):
            if p and p.poll() is None:
                p.terminate()
                try:
                    p.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    p.kill()


if __name__ == "__main__":
    main()
