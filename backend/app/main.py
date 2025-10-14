from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
import sqlite3
import pandas as pd
import logging
import hashlib
import os
from dotenv import load_dotenv
from .config import settings
from .model import satisfaction_model
from .preprocessing import preprocessor
from .utils import get_db_data, validate_input_data
import sys
from pathlib import Path

# Cargar variables de entorno
load_dotenv()

# Configurar logging de seguridad
security_logger = logging.getLogger("security.backend")
security_logger.setLevel(logging.INFO)

# Asegurar que el directorio raíz esté en el path
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Funciones de seguridad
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

app = FastAPI(title=settings.APP_NAME, version=settings.VERSION)

# Configurar CORS de forma segura
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:8501,http://127.0.0.1:8501").split(",")
ENV_MODE = os.getenv("ENV", "development")

if ENV_MODE == "production":
    security_logger.info("Modo PRODUCCIÓN: CORS restringido")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "Authorization"],
    )
else:
    security_logger.warning("Modo DESARROLLO: CORS permisivo")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Modelos Pydantic para validación
class PredictionInput(BaseModel):
    data: Dict[str, Any]

class BatchPredictionInput(BaseModel):
    data_list: List[Dict[str, Any]]

class ModelSwitchInput(BaseModel):
    model_name: str
    
    # Allow fields starting with 'model_' without triggering protected namespace warning (Pydantic v2)
    model_config = {
        "protected_namespaces": ()
    }

def get_db_connection():
    """Conectar a la base de datos SQLite con validación de seguridad"""
    try:
        # Validar ruta de la base de datos
        validated_db_path = validate_path(Path(settings.DB_PATH))
        if not verify_file_integrity(validated_db_path):
            security_logger.error(f"Base de datos no accesible: {validated_db_path}")
            raise HTTPException(status_code=500, detail="Base de datos no disponible")
        
        conn = sqlite3.connect(str(validated_db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        security_logger.info("Conexión a base de datos establecida")
        return conn
    except ValueError as e:
        security_logger.error(f"Path de base de datos inválido: {e}")
        raise HTTPException(status_code=500, detail="Configuración de base de datos inválida")

@app.on_event("startup")
async def startup_event():
    """Cargar un modelo disponible al iniciar la aplicación con validación de seguridad."""
    security_logger.info("Iniciando backend FastAPI")
    security_logger.info(f"Modo: {ENV_MODE}")
    print("Cargando modelos de ML...")
    security_logger.info("Cargando modelos de ML...")
    preferred = "logistic_regression_base"
    try_order = []
    if preferred in settings.MODEL_BASIC_PATHS:
        try_order.append(preferred)
    try_order += [k for k in settings.MODEL_BASIC_PATHS.keys() if k != preferred]

    loaded = False
    for name in try_order:
        try:
            if satisfaction_model.load_model(name):
                print(f"Modelo '{name}' cargado exitosamente")
                loaded = True
                break
        except Exception as e:
            print(f"No se pudo cargar el modelo '{name}': {e}")
    if not loaded:
        print(f"No se pudo cargar ningún modelo de {list(settings.MODEL_BASIC_PATHS.keys())}")

@app.get("/")
async def root():
    return {
        "message": "Airline Satisfaction API",
        "version": settings.VERSION,
        "endpoints": {
            "docs": "/docs",
            "predict": "/predict",
            "features": "/features",
            "health": "/health",
        }
    }

@app.post("/predict")
async def predict(input_data: PredictionInput):
    """Realizar predicción de satisfacción"""
    try:
        # Validar contra las features del modelo activo (si disponible)
        active_model = satisfaction_model.loaded_models.get(satisfaction_model.current_model)
        if not validate_input_data(input_data.data, model=active_model):
            raise HTTPException(status_code=400, detail="Datos de entrada no compatibles con el modelo activo")
        
        result = satisfaction_model.predict(input_data.data)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict/batch")
async def batch_predict(input_data: BatchPredictionInput):
    """Realizar predicciones por lote"""
    try:
        active_model = satisfaction_model.loaded_models.get(satisfaction_model.current_model)
        for data in input_data.data_list:
            if not validate_input_data(data, model=active_model):
                raise HTTPException(status_code=400, detail="Datos de entrada no compatibles en uno o más registros")
        results = satisfaction_model.batch_predict(input_data.data_list)
        return {"predictions": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/features")
async def get_features():
    """Obtener lista de características esperadas por el modelo activo"""
    active_model = satisfaction_model.loaded_models.get(satisfaction_model.current_model)
    feature_names = []
    if active_model is not None and hasattr(active_model, "feature_names_in_") and getattr(active_model, "feature_names_in_", None) is not None:
        feature_names = list(active_model.feature_names_in_)
    return {
        "model": satisfaction_model.current_model,
        "feature_names": feature_names,
    }

@app.get("/model/info")
async def model_info():
    """Información de modelos disponibles y cargados."""
    try:
        return satisfaction_model.get_model_info()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/model/switch")
async def model_switch(input_data: ModelSwitchInput):
    """Cambiar el modelo activo a uno de los configurados en settings.MODEL_BASIC_PATHS."""
    try:
        ok = satisfaction_model.load_model(input_data.model_name)
        if not ok:
            raise HTTPException(status_code=400, detail=f"No se pudo cargar el modelo '{input_data.model_name}'")
        return satisfaction_model.get_model_info()
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    """Comprobación simple de salud."""
    return {
        "status": "ok",
        "model_loaded": satisfaction_model.current_model is not None,
        "current_model": satisfaction_model.current_model,
        "version": settings.VERSION,
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)