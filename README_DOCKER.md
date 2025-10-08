## Requisitos
- Docker y Docker Compose
- Un `requirements.txt` en la raíz (el equipo mantiene las dependencias)

## Servicios y rutas reales de la app
- **API (FastAPI)**: `backend/app/main.py` con una instancia `app`.
  - Se arranca con Uvicorn: `uvicorn backend.app.main:app --host 0.0.0.0 --port 8000`.
  - Endpoints útiles: `/` (info) y `/docs` (Swagger UI).
- **UI (Streamlit, opcional)**: `frontend/app.py`.
  - Si existe contenido, se arranca como `streamlit run frontend/app.py --server.port=8501 --server.address=0.0.0.0`.
- **EDA (JupyterLab)**: entorno interactivo en el puerto 8888.
- **Entrenamiento (opcional)**: si el equipo define un script, puede ejecutarse como job puntual.

## Perfiles disponibles (docker compose)
- `api`: expone `${API_PORT:-8000}` (por defecto 8000)
- `ui`: expone `${UI_PORT:-8501}` (por defecto 8501)
- `eda`: expone `${EDA_PORT:-8888}` (por defecto 8888)
- `train`: job puntual de entrenamiento (si se define)

## Comandos útiles

### Construir imágenes
```bash
docker compose build
```

### API
```bash
docker compose --profile api up
# Comprobar:
curl http://localhost:${API_PORT:-8000}/
# Documentación:
open http://localhost:${API_PORT:-8000}/docs
```

### UI (si está implementada)
```bash
docker compose --profile ui up
# Abrir: http://localhost:${UI_PORT:-8501}
```

### EDA (JupyterLab)
```bash
docker compose --profile eda up
# Abrir: http://localhost:${EDA_PORT:-8888}
```

### Entrenamiento (one-off, si está definido)
```bash
docker compose run --rm --profile train train
```

## Variables de entorno (.env)
Duplicar `.env.example` como `.env` y ajustar puertos/rutas si es necesario. No incluyas secretos en el repositorio.

Variables soportadas típicamente:
- `API_PORT` (por defecto 8000)
- `UI_PORT` (por defecto 8501)
- `EDA_PORT` (por defecto 8888)
- `MODEL_PATH` (ruta de modelos si aplica, por ejemplo `models/model.joblib`)

## Volúmenes
- `./models` se monta en `/app/models` para compartir artefactos de ML entre servicios.
- `./data` se monta en `/app/data` para acceso a datasets locales.

## Notas de implementación
- La imagen base es `python:3.11-slim`.
- `requirements.txt` se usa para cache de dependencias; actualízalo cuando cambien.
- Cada servicio define su `command` en `docker-compose.yml`; el Dockerfile es común.

## Observaciones sobre docker-compose.yml
El fichero `docker-compose.yml` debe reflejar estos puntos para que los comandos anteriores funcionen:
- La **API** usa `uvicorn backend.app.main:app` y mapea `${API_PORT:-8000}:8000`.
- La **UI** (si existe) ejecuta `streamlit run frontend/app.py --server.port=8501` y mapea `${UI_PORT:-8501}:8501`.
- EDA mapea `${EDA_PORT:-8888}:8888`.
- La clave correcta es `volumes:` y `ports:` (ojo a posibles erratas).
Si ves errores de puertos/volúmenes, revisa y corrige el `docker-compose.yml` en consecuencia.