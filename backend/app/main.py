from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
import sqlite3
import pandas as pd
from .config import settings
from .model import satisfaction_model
from .preprocessing import preprocessor
from .utils import get_db_data, validate_input_data
import sys
from pathlib import Path

# Asegurar que el directorio raíz esté en el path
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
    
app = FastAPI(title=settings.APP_NAME, version=settings.VERSION)

# Configurar CORS en la aplicación FastAPI
app.add_middleware(
    CORSMiddleware,  # Middleware que maneja las políticas de CORS
    allow_origins=["*"],  # Permite solicitudes desde cualquier dominio (* significa todos)
    allow_methods=["*"],  # Permite todos los métodos HTTP (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Permite todos los headers en las solicitudes
)


# Modelos Pydantic para validación
class PredictionInput(BaseModel):
    data: Dict[str, Any]

class BatchPredictionInput(BaseModel):
    data_list: List[Dict[str, Any]]

class ModelSwitchInput(BaseModel):
    model_name: str

def get_db_connection():
    """Conectar a la base de datos SQLite"""
    conn = sqlite3.connect(settings.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.on_event("startup")
async def startup_event():
    """Cargar un modelo disponible al iniciar la aplicación (solo modelos definidos en settings.MODEL_BASIC_PATHS)."""
    print("Cargando modelos de ML...")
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