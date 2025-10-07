# Base Python 3.11 
FROM python:3.11-slim


# Buenas prácticas y reproducibilidad
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app


# Dependencias de sistemas mínimas; añadir más si algún equipo lo requiriera
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential curl wget ca-certificates \
&& rm -rf /var/lib/apt/lists/*

# Directorio de Trabajo estándar
WORKDIR /app

## Instala dependencias primero para aprovechar caché
## Se espera que el equipo mantenga requirements.txt actualizado
COPY requirements.txt /app/requirements.txt
RUN pip install --upgrade pip && pip install -r /app/requirements.txt

## Copia del código
COPY . /app

## Usuario no root por seguridad
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

## Comando por defecto: orquesta ETL, SQL, backend y frontend
CMD ["python", "run_pipeline.py"]