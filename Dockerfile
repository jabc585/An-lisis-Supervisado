FROM python:3.11-slim

# Metadatos
LABEL maintainer="AI Classification Team"
LABEL description="Airline Passenger Satisfaction - Full Pipeline"
LABEL version="1.0.0"

# Variables de entorno para Python
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DEBIAN_FRONTEND=noninteractive

# Establecer directorio de trabajo
WORKDIR /app

# Instalar dependencias del sistema necesarias
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    build-essential \
    wget \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Copiar archivos de requirements
COPY requirements.txt ./

# Instalar dependencias de Python
# Instalar dependencias desde requirements.txt
RUN pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -r requirements.txt

# Copiar el resto del código del proyecto
COPY . .

# Crear directorios necesarios si no existen
RUN mkdir -p \
    data/external \
    data/processed \
    data/raw \
    models \
    notebooks/output \
    backend/app \
    frontend

# Dar permisos de ejecución al script principal
RUN chmod +x run_pipeline.py 2>/dev/null || true

# Exponer puertos
# 8000: FastAPI Backend
# 8501: Streamlit Frontend
# 8888: Jupyter Lab
EXPOSE 8000 8501 8888

# Healthcheck para verificar que la aplicación está funcionando
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD wget -qO- http://localhost:8000/health || exit 1

# Comando por defecto: ejecutar el pipeline completo
# Puede ser sobrescrito por docker-compose
CMD ["python", "run_pipeline.py"]