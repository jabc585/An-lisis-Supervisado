# Base Python 3.11 
FROM python:3.11-slim

# Buenas prácticas y reproducibilidad
ENV PYRTHONDONTWRITEBYTECODE=1 \
    PYRHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app

# Dependencias de sistemas mínimas; añadir más si algún equipo lo requiriera
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential curl wget ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# Directorio de trabajo estándar
WORKDIR /app

# Instala dependencias primero para aprovechar caché
# Se espera que el equipo mantenga requirements.txt actualizado
COPY requirements.txt /app/requirements.txt
RUN pip install --upgrade pip && pip install -r /app/requirements.txt

# Copia del código
COPY . /app

# Ususario no root por seguridad
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

# Sin CMD por defecto ya que docker-compose define el comando de cada servicio