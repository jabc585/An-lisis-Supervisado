## Requisitos
- Docker y Docker Compose
- Un `requirements.txt` en la raíz (el equipo mantiene las dependencias)

## Perfiles disponibles
- `api`: levanta la API (Uvicorn / FastAPI) en `${API_PORT:-8000}`
- `ui`: levanta la UI (Streamlit) en `${UI_PORT:-8501}`
- `eda`: levanta JupyterLab en `${EDA_PORT:-8888}`
- `train`: ejecuta el script de entrenamiento (`python -m src.ml.train`) y termina

> Contractos:
> - La API debe estar en `src/api/main.py` con una instancia `app`.
> - La UI debe estar en `src/ui/app.py`.
> - El entrenamiento debe ser invocable como módulo `src.ml.train` y guardar el modelo en `${MODEL_PATH}` (por defecto `models/model.joblib`).

## Comandos útiles

### Construir imágenes
```bash
docker compose build
```

### API
```bash
docker compose --profile api up
# Comprobar salud:
curl http://localhost:${API_PORT:-8000}/health
```

### UI
```bash
docker compose --profile ui up
# Abrir: http://localhost:${UI_PORT:-8501}
```

### EDA (JupyterLab)
```bash
docker compose --profile eda up
# Abrir: http://localhost:${EDA_PORT:-8888}
```

### Entrenamiento (one-off)
```bash
docker compose run --rm --profile train train
# El modelo se guarda en ./models (o en ${MODEL_PATH})
```

## Variables de entorno (.env)
Copia `.env.example` a `.env` y ajusta puertos/rutas si es necesario. No incluir secretos en el repositorio.

## Volúmenes
- `./models` se monta en `/app/models` para compartir artefactos de ML entre servicios sin reconstruir imágenes.
- `./data` se monta en `/app/data` para acceso a datasets locales en EDA/entrenamiento.

## Notas de implementación
- La imagen base es `python:3.11-slim` para cumplir versión y minimizar tamaño.
- `requirements.txt` es cacheado; actualízalo cuando cambien dependencias.
- Cada servicio define su `command` en `docker-compose.yml`; el Dockerfile es común.