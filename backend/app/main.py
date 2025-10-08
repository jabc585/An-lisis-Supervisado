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
    """Cargar modelos al iniciar la aplicación"""
    print("Cargando modelos de ML...")
    # Intentar con modelo básico por defecto
    success = satisfaction_model.load_model("logistic_regression_base")
    if success:
        print("Modelo básico 'logistic_regression_base' cargado exitosamente")
    else:
        # Fallback a legacy si no existe el básico
        print("Fallo cargando 'logistic_regression_base'. Probando 'logistic' legacy...")
        success_legacy = satisfaction_model.load_model("logistic")
        if success_legacy:
            print("Modelo legacy 'logistic' cargado exitosamente")
            print("No se pudo cargar ningún modelo en el arranque")

@app.get("/")
async def root():
    return {
        "message": "Airline Satisfaction API",
        "version": settings.VERSION,
        "endpoints": {
            "docs": "/docs",
            "passengers": "/passengers",
            "stats": "/stats",
            "predict": "/predict",
            "model_info": "/model/info"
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

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)